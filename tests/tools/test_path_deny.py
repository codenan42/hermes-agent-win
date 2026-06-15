"""Tests for is_path_denied() — verifies path access control blocks sensitive files."""

import os
import json
import pytest
from pathlib import Path

from tools.file_operations import is_path_denied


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


class TestPathAllowed:
    def test_tmp_file(self):
        assert is_path_denied("/tmp/safe_file.txt") is False

    def test_project_file(self):
        assert is_path_denied("/home/user/project/main.py") is False


class TestUnifiedAccessControl:
    """Verifies is_path_denied integration in core file tools."""

    class MockEnv:
        def __init__(self):
            self.cwd = "/"

        def execute(self, command, cwd=None, **kwargs):
            if "wc -c" in command:
                return {"output": "100", "returncode": 0}
            if "test -e" in command:
                return {"output": "exists", "returncode": 0}
            return {"output": "mock output", "returncode": 0}

    def test_read_file_denied(self):
        from tools.file_operations import ShellFileOperations
        env = self.MockEnv()
        file_ops = ShellFileOperations(env)
        result = file_ops.read_file("/etc/shadow")
        assert result.error is not None
        assert "Access denied" in result.error
        assert result.content == ""

    def test_search_files_denied(self):
        from tools.file_operations import ShellFileOperations
        env = self.MockEnv()
        file_ops = ShellFileOperations(env)
        result = file_ops.search("pattern", path="/etc/shadow")
        assert result.error is not None
        assert "Search denied" in result.error
        assert result.total_count == 0

    @pytest.mark.asyncio
    async def test_vision_analyze_denied(self):
        from tools.vision_tools import vision_analyze_tool
        result_json = await vision_analyze_tool("/etc/shadow", "what is this")
        result = json.loads(result_json)
        assert result["success"] is False
        assert "Access denied" in result["error"]

    def test_transcription_denied(self):
        from tools.transcription_tools import transcribe_audio
        result = transcribe_audio("/etc/shadow")
        assert result["success"] is False
        assert "Access denied" in result["error"]

    def test_patch_delete_denied(self):
        from tools.file_operations import ShellFileOperations
        from tools.patch_parser import parse_v4a_patch, apply_v4a_operations
        env = self.MockEnv()
        file_ops = ShellFileOperations(env)
        patch = "*** Begin Patch\n*** Delete File: /etc/shadow\n*** End Patch"
        ops, err = parse_v4a_patch(patch)
        assert err is None
        result = apply_v4a_operations(ops, file_ops)
        assert result.success is False
        assert "Access denied" in result.error
