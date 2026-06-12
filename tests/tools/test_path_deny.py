"""Tests for is_path_denied() — verifies Unified Path Access Control blocks sensitive paths."""

import os
import pytest
import json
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


class TestPathAllowed:
    def test_tmp_file(self):
        assert is_path_denied("/tmp/safe_file.txt") is False

    def test_project_file(self):
        assert is_path_denied("/home/user/project/main.py") is False


class TestPathResolution:
    def test_dot_dot_traversal(self, tmp_path):
        # Create a sensitive file and try to access it via ..
        home = Path.home()
        ssh_dir = home / ".ssh"
        # We don't need to create the real file, just check if the logic handles it
        path = str(home / "project" / ".." / ".ssh" / "id_rsa")
        assert is_path_denied(path) is True

    def test_symlink_denial(self, tmp_path):
        # Create a symlink to a denied path
        sensitive = "/etc/shadow"
        link_path = tmp_path / "evil_link"
        try:
            os.symlink(sensitive, link_path)
            assert is_path_denied(str(link_path)) is True
        except (OSError, PermissionError):
            # Might fail in some restricted CI environments; skip if so
            pass


class TestShellFileOperationsSecurity:
    @pytest.fixture
    def mock_env(self):
        env = MagicMock()
        env.execute.return_value = {"output": "some output", "returncode": 0}
        return env

    def test_read_denied(self, mock_env):
        ops = ShellFileOperations(mock_env)
        result = ops.read_file("/etc/shadow")
        assert result.error is not None
        assert "Read denied" in result.error
        mock_env.execute.assert_not_called()

    def test_write_denied(self, mock_env):
        ops = ShellFileOperations(mock_env)
        result = ops.write_file("/etc/shadow", "data")
        assert result.error is not None
        assert "Write denied" in result.error
        mock_env.execute.assert_not_called()

    def test_patch_denied(self, mock_env):
        ops = ShellFileOperations(mock_env)
        result = ops.patch_replace("/etc/shadow", "old", "new")
        assert result.error is not None
        assert "Write denied" in result.error
        mock_env.execute.assert_not_called()

    def test_search_denied(self, mock_env):
        ops = ShellFileOperations(mock_env)
        result = ops.search("pattern", path="/etc/sudoers.d")
        assert result.error is not None
        assert "Search denied" in result.error
        mock_env.execute.assert_not_called()


class TestOtherToolsSecurity:
    @pytest.mark.asyncio
    async def test_vision_analyze_denied(self):
        from tools.vision_tools import vision_analyze_tool
        result_json = await vision_analyze_tool("/etc/shadow", "what is this?")
        result = json.loads(result_json)
        assert result["success"] is False
        assert "Access denied" in result["error"]

    @pytest.mark.asyncio
    async def test_transcription_denied(self):
        from tools.transcription_tools import transcribe_audio
        result = transcribe_audio("/etc/shadow")
        assert result["success"] is False
        assert "Access denied" in result["error"]

    def test_patch_parser_delete_denied(self):
        from tools.patch_parser import _apply_delete
        op = MagicMock()
        op.file_path = "/etc/shadow"
        file_ops = MagicMock()
        success, msg = _apply_delete(op, file_ops)
        assert success is False
        assert "Delete denied" in msg

    def test_patch_parser_move_denied(self):
        from tools.patch_parser import _apply_move
        op = MagicMock()
        op.file_path = "/etc/shadow"
        op.new_path = "/tmp/stolen_shadow"
        file_ops = MagicMock()
        success, msg = _apply_move(op, file_ops)
        assert success is False
        assert "Move source denied" in msg

        op.file_path = "/tmp/safe"
        op.new_path = "/etc/shadow"
        success, msg = _apply_move(op, file_ops)
        assert success is False
        assert "Move destination denied" in msg
