"""Tests for is_path_denied() — verifies deny list blocks sensitive paths for all operations."""

import os
import json
import pytest
from pathlib import Path
from unittest.mock import MagicMock

from tools.file_operations import is_path_denied, ShellFileOperations
from tools.patch_parser import _apply_delete, _apply_move, PatchOperation, OperationType
from tools.transcription_tools import _validate_audio_file


class TestPathDenyExactPaths:
    def test_etc_shadow(self):
        assert is_path_denied("/etc/shadow") is True

    def test_etc_passwd(self):
        assert is_path_denied("/etc/passwd") is True

    def test_etc_sudoers(self):
        assert is_path_denied("/etc/sudoers") is True

    def test_ssh_authorized_keys(self):
        # Check path within home directory
        path = os.path.join(str(Path.home()), ".ssh", "authorized_keys")
        assert is_path_denied(path) is True

    def test_hermes_config(self):
        home = str(Path.home())
        assert is_path_denied(os.path.join(home, ".hermes", "config.yaml")) is True
        assert is_path_denied(os.path.join(home, ".hermes", ".env")) is True

    def test_shell_profiles(self):
        home = str(Path.home())
        for name in [".bashrc", ".zshrc", ".profile", ".bash_profile", ".zprofile"]:
            assert is_path_denied(os.path.join(home, name)) is True, f"{name} should be denied"


class TestPathDenyPrefixes:
    def test_ssh_prefix(self):
        path = os.path.join(str(Path.home()), ".ssh", "some_key")
        assert is_path_denied(path) is True

    def test_aws_prefix(self):
        path = os.path.join(str(Path.home()), ".aws", "credentials")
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


class TestShellFileOperationsDeny:
    @pytest.fixture
    def file_ops(self):
        env = MagicMock()
        env.execute.return_value = {"output": "", "returncode": 0}
        return ShellFileOperations(env, cwd="/app")

    def test_read_file_denied(self, file_ops):
        result = file_ops.read_file("/etc/shadow")
        assert result.error is not None
        assert "Read denied" in result.error

    def test_write_file_denied(self, file_ops):
        result = file_ops.write_file("/etc/shadow", "data")
        assert result.error is not None
        assert "Write denied" in result.error

    def test_search_denied(self, file_ops):
        result = file_ops.search("pattern", path="/etc/sudoers.d")
        assert result.error is not None
        assert "Search denied" in result.error

    def test_patch_replace_denied(self, file_ops):
        result = file_ops.patch_replace("/etc/shadow", "old", "new")
        assert result.error is not None
        assert "Write denied" in result.error


class TestOtherToolsDeny:
    def test_patch_parser_delete_denied(self):
        file_ops = MagicMock()
        op = PatchOperation(operation=OperationType.DELETE, file_path="/etc/shadow")
        success, message = _apply_delete(op, file_ops)
        assert success is False
        assert "Delete denied" in message

    def test_patch_parser_move_denied_source(self):
        file_ops = MagicMock()
        op = PatchOperation(operation=OperationType.MOVE, file_path="/etc/shadow", new_path="/tmp/dest")
        success, message = _apply_move(op, file_ops)
        assert success is False
        assert "Move denied" in message

    def test_patch_parser_move_denied_dest(self):
        file_ops = MagicMock()
        op = PatchOperation(operation=OperationType.MOVE, file_path="/tmp/src", new_path="/etc/shadow")
        success, message = _apply_move(op, file_ops)
        assert success is False
        assert "Move denied" in message

    @pytest.mark.asyncio
    async def test_vision_tool_denied(self):
        from tools.vision_tools import vision_analyze_tool
        result_json = await vision_analyze_tool("/etc/shadow", "what is this?")
        result = json.loads(result_json)
        assert result["success"] is False
        assert "Read denied" in result["error"]

    def test_transcription_tool_denied(self):
        result = _validate_audio_file("/etc/shadow")
        assert result is not None
        assert result["success"] is False
        assert "Read denied" in result["error"]
