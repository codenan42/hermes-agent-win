"""Tests for is_path_denied() — verifies deny list blocks sensitive paths for all operations."""

import os
import json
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


class TestPathAllowed:
    def test_tmp_file(self):
        assert is_path_denied("/tmp/safe_file.txt") is False

    def test_project_file(self):
        assert is_path_denied("/home/user/project/main.py") is False


class TestShellFileOperationsPathDenial:
    @pytest.fixture
    def mock_env(self):
        env = MagicMock()
        env.execute.return_value = {"output": "", "returncode": 0}
        return env

    @pytest.fixture
    def file_ops(self, mock_env):
        return ShellFileOperations(mock_env)

    def test_read_denied(self, file_ops):
        result = file_ops.read_file("/etc/shadow")
        assert result.error is not None
        assert "Access denied" in result.error
        file_ops.env.execute.assert_not_called()

    def test_write_denied(self, file_ops):
        result = file_ops.write_file("/etc/shadow", "data")
        assert result.error is not None
        assert "Access denied" in result.error
        file_ops.env.execute.assert_not_called()

    def test_patch_denied(self, file_ops):
        result = file_ops.patch_replace("/etc/shadow", "old", "new")
        assert result.error is not None
        assert "Access denied" in result.error
        file_ops.env.execute.assert_not_called()

    def test_search_denied(self, file_ops):
        result = file_ops.search("pattern", path="/etc/shadow")
        assert result.error is not None
        assert "Access denied" in result.error
        file_ops.env.execute.assert_not_called()


@pytest.mark.asyncio
async def test_vision_tool_denied():
    from tools.vision_tools import vision_analyze_tool
    sensitive_path = "/etc/shadow"
    result_json = await vision_analyze_tool(sensitive_path, "what is this?")
    result = json.loads(result_json)
    assert result["success"] is False
    assert "Access denied" in result["error"]


def test_transcription_tool_denied():
    from tools.transcription_tools import transcribe_audio
    sensitive_path = "/etc/shadow"
    result = transcribe_audio(sensitive_path)
    assert result["success"] is False
    assert "Access denied" in result["error"]


def test_patch_parser_delete_denied():
    from tools.patch_parser import _apply_delete, PatchOperation, OperationType
    mock_file_ops = MagicMock()
    op = PatchOperation(operation=OperationType.DELETE, file_path="/etc/shadow")
    success, error = _apply_delete(op, mock_file_ops)
    assert success is False
    assert "Access denied" in error
    mock_file_ops.read_file.assert_not_called()


def test_patch_parser_move_denied():
    from tools.patch_parser import _apply_move, PatchOperation, OperationType
    mock_file_ops = MagicMock()

    # Source denied
    op1 = PatchOperation(operation=OperationType.MOVE, file_path="/etc/shadow", new_path="/tmp/dest")
    success1, error1 = _apply_move(op1, mock_file_ops)
    assert success1 is False
    assert "Access denied" in error1

    # Destination denied
    op2 = PatchOperation(operation=OperationType.MOVE, file_path="/tmp/src", new_path="/etc/shadow")
    success2, error2 = _apply_move(op2, mock_file_ops)
    assert success2 is False
    assert "Access denied" in error2

    mock_file_ops._exec.assert_not_called()
