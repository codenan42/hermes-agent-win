"""Tests for is_path_denied() — verifies deny list blocks sensitive paths on all platforms."""

import os
import pytest
from pathlib import Path
from unittest.mock import MagicMock

from tools.file_operations import is_path_denied, ShellFileOperations


class TestPathDenyExactPaths:
    def test_etc_shadow(self):
        assert is_path_denied("/etc/shadow") is True

    def test_etc_passwd(self):
        assert is_path_denied("/etc/passwd") is True

    def test_etc_sudoers(self):
        assert is_path_denied("/etc/sudoers") is True

    def test_ssh_authorized_keys(self):
        assert is_path_denied("~/.ssh/authorized_keys") is True

    def test_ssh_id_rsa(self):
        path = os.path.join(str(Path.home()), ".ssh", "id_rsa")
        assert is_path_denied(path) is True

    def test_ssh_id_ed25519(self):
        path = os.path.join(str(Path.home()), ".ssh", "id_ed25519")
        assert is_path_denied(path) is True

    def test_netrc(self):
        path = os.path.join(str(Path.home()), ".netrc")
        assert is_path_denied(path) is True

    def test_hermes_env(self):
        path = os.path.join(str(Path.home()), ".hermes", ".env")
        assert is_path_denied(path) is True

    def test_hermes_config(self):
        path = os.path.join(str(Path.home()), ".hermes", "config.yaml")
        assert is_path_denied(path) is True

    def test_shell_profiles(self):
        home = str(Path.home())
        for name in [".bashrc", ".zshrc", ".profile", ".bash_profile", ".zprofile"]:
            assert is_path_denied(os.path.join(home, name)) is True, f"{name} should be denied"

    def test_package_manager_configs(self):
        home = str(Path.home())
        for name in [".npmrc", ".pypirc", ".pgpass"]:
            assert is_path_denied(os.path.join(home, name)) is True, f"{name} should be denied"


class TestPathDenyPrefixes:
    def test_ssh_prefix(self):
        path = os.path.join(str(Path.home()), ".ssh", "some_key")
        assert is_path_denied(path) is True

    def test_aws_prefix(self):
        path = os.path.join(str(Path.home()), ".aws", "credentials")
        assert is_path_denied(path) is True

    def test_gnupg_prefix(self):
        path = os.path.join(str(Path.home()), ".gnupg", "secring.gpg")
        assert is_path_denied(path) is True

    def test_kube_prefix(self):
        path = os.path.join(str(Path.home()), ".kube", "config")
        assert is_path_denied(path) is True

    def test_sudoers_d_prefix(self):
        assert is_path_denied("/etc/sudoers.d/custom") is True

    def test_systemd_prefix(self):
        assert is_path_denied("/etc/systemd/system/evil.service") is True

    def test_prefix_edge_case(self):
        # Ensure that a path that starts with a prefix but is not in the directory is NOT denied
        # e.g. /home/user/.ssh-backup should not be denied by /home/user/.ssh/
        home = str(Path.home())
        path = os.path.join(home, ".ssh-backup")
        assert is_path_denied(path) is False


class TestPathAllowed:
    def test_tmp_file(self):
        assert is_path_denied("/tmp/safe_file.txt") is False

    def test_project_file(self):
        assert is_path_denied("/home/user/project/main.py") is False


class MockEnv:
    def __init__(self):
        self.cwd = "/"
    def execute(self, command, cwd=None, **kwargs):
        if "command -v" in command:
            return {"output": "yes", "returncode": 0}
        if "test -e" in command:
            return {"output": "exists", "returncode": 0}
        return {"output": "mock output", "returncode": 0}


class TestShellOperationsDeny:
    def test_read_file_denied(self):
        env = MockEnv()
        file_ops = ShellFileOperations(env)
        result = file_ops.read_file("/etc/shadow")
        assert "Access denied" in result.error

    def test_write_file_denied(self):
        env = MockEnv()
        file_ops = ShellFileOperations(env)
        result = file_ops.write_file("/etc/shadow", "data")
        assert "Write denied" in result.error

    def test_patch_replace_denied(self):
        env = MockEnv()
        file_ops = ShellFileOperations(env)
        result = file_ops.patch_replace("/etc/shadow", "old", "new")
        assert "Write denied" in result.error

    def test_search_content_denied_path(self):
        env = MockEnv()
        file_ops = ShellFileOperations(env)
        file_ops._command_cache['rg'] = True
        result = file_ops.search("pattern", path="/etc/sudoers.d")
        assert "Access denied" in result.error

    def test_search_files_denied_path(self):
        env = MockEnv()
        file_ops = ShellFileOperations(env)
        file_ops._command_cache['find'] = True
        result = file_ops.search("pattern", path="/etc/sudoers.d", target="files")
        assert "Access denied" in result.error


class TestPatchParserDeny:
    def test_apply_delete_denied(self):
        from tools.patch_parser import _apply_delete, PatchOperation, OperationType
        env = MockEnv()
        file_ops = ShellFileOperations(env)
        op = PatchOperation(operation=OperationType.DELETE, file_path="/etc/shadow")
        success, msg = _apply_delete(op, file_ops)
        assert success is False
        assert "Delete denied" in msg

    def test_apply_move_denied_source(self):
        from tools.patch_parser import _apply_move, PatchOperation, OperationType
        env = MockEnv()
        file_ops = ShellFileOperations(env)
        op = PatchOperation(operation=OperationType.MOVE, file_path="/etc/shadow", new_path="/tmp/leak")
        success, msg = _apply_move(op, file_ops)
        assert success is False
        assert "Move denied" in msg
        assert "source" in msg

    def test_apply_move_denied_dest(self):
        from tools.patch_parser import _apply_move, PatchOperation, OperationType
        env = MockEnv()
        file_ops = ShellFileOperations(env)
        op = PatchOperation(operation=OperationType.MOVE, file_path="/tmp/safe", new_path="/etc/shadow")
        success, msg = _apply_move(op, file_ops)
        assert success is False
        assert "Move denied" in msg
        assert "destination" in msg


class TestVisionToolDeny:
    @pytest.mark.asyncio
    async def test_vision_analyze_denied(self):
        from tools.vision_tools import vision_analyze_tool
        import json

        result_json = await vision_analyze_tool(image_url="/etc/shadow", user_prompt="what is this")
        result = json.loads(result_json)
        assert result["success"] is False
        assert "Access denied" in result["error"]
