"""Tests for is_path_denied() — verifies deny list blocks sensitive paths for all access types."""

import os
import json
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

from tools.file_operations import is_path_denied, ShellFileOperations


class TestPathDenyExactPaths:
    def test_etc_shadow(self):
        assert is_path_denied("/etc/shadow") is True

    def test_etc_passwd(self):
        assert is_path_denied("/etc/passwd") is True

    def test_etc_sudoers(self):
        assert is_path_denied("/etc/sudoers") is True

    def test_ssh_authorized_keys(self):
        # uses os.path.expanduser which might not expand ~ in some environments,
        # but we use Path.home() in our list building.
        # Actually is_path_denied uses os.path.expanduser(path)
        path = os.path.join(str(Path.home()), ".ssh", "authorized_keys")
        assert is_path_denied(path) is True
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


class TestSecurityRobustness:
    def test_fail_closed_on_exception(self):
        with patch("os.path.expanduser", side_effect=Exception("Explosion")):
            assert is_path_denied("/any/path") is True


class TestUnifiedAccessControl:
    """Verifies that is_path_denied is integrated into all ShellFileOperations methods."""

    @pytest.fixture
    def file_ops(self):
        mock_env = MagicMock()
        mock_env.execute.return_value = {"output": "", "returncode": 0}
        ops = ShellFileOperations(mock_env)
        # Mock command existence checks to avoid falling through to "rg not found" error
        ops._command_cache = {"rg": True, "grep": True, "find": True}
        return ops

    def test_read_file_denied(self, file_ops):
        result = file_ops.read_file("/etc/shadow")
        assert result.error is not None
        assert "Access denied" in result.error

    def test_write_file_denied(self, file_ops):
        result = file_ops.write_file("/etc/shadow", "data")
        assert result.error is not None
        assert "Write denied" in result.error

    def test_patch_replace_denied(self, file_ops):
        result = file_ops.patch_replace("/etc/shadow", "old", "new")
        assert result.error is not None
        assert "Write denied" in result.error

    def test_search_denied(self, file_ops):
        result = file_ops.search("pattern", path="/etc/sudoers.d")
        assert result.error is not None
        assert "Access denied" in result.error

    def test_delete_denied(self, file_ops):
        from tools.patch_parser import PatchOperation, OperationType, _apply_delete
        op = PatchOperation(operation=OperationType.DELETE, file_path="/etc/shadow")
        success, message = _apply_delete(op, file_ops)
        assert success is False
        assert "Delete denied" in message

    def test_move_source_denied(self, file_ops):
        from tools.patch_parser import PatchOperation, OperationType, _apply_move
        op = PatchOperation(operation=OperationType.MOVE, file_path="/etc/shadow", new_path="/tmp/shadow")
        success, message = _apply_move(op, file_ops)
        assert success is False
        assert "Move denied" in message
        assert "source" in message

    def test_move_destination_denied(self, file_ops):
        from tools.patch_parser import PatchOperation, OperationType, _apply_move
        op = PatchOperation(operation=OperationType.MOVE, file_path="/tmp/safe", new_path="/etc/shadow")
        success, message = _apply_move(op, file_ops)
        assert success is False
        assert "Move denied" in message
        assert "destination" in message


class TestOtherToolsAccessControl:
    """Verifies integration in vision and transcription tools."""

    @pytest.mark.asyncio
    async def test_vision_analyze_denied(self):
        from tools.vision_tools import vision_analyze_tool

        # Mock Path.is_file to return True so it enters the local file path logic
        with patch("tools.vision_tools.Path") as mock_path_cls:
            mock_path_instance = mock_path_cls.return_value
            mock_path_instance.is_file.return_value = True

            result_json = await vision_analyze_tool("/etc/shadow", "what is this")
            result = json.loads(result_json)
            assert result["success"] is False
            assert "Access denied" in result["error"]

    def test_transcription_validate_denied(self):
        from tools.transcription_tools import _validate_audio_file
        result = _validate_audio_file("/etc/shadow")
        assert result is not None
        assert result["success"] is False
        assert "Access denied" in result["error"]
