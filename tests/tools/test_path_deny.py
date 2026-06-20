"""Tests for Unified Path Access Control — verifies blocking of sensitive paths across all file tools."""

import os
import json
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

from tools.file_operations import is_path_denied, ShellFileOperations
from tools.vision_tools import vision_analyze_tool
from tools.patch_parser import PatchOperation, OperationType, _apply_delete, _apply_move
from tools.transcription_tools import _validate_audio_file

# =========================================================================
# Core path denial logic
# =========================================================================

class TestIsPathDenied:
    def test_exact_matches(self):
        # System files
        assert is_path_denied("/etc/shadow") is True
        assert is_path_denied("/etc/passwd") is True
        assert is_path_denied("/etc/sudoers") is True

        # User credentials (using os.path.join for platform safety)
        home = str(Path.home())
        assert is_path_denied(os.path.join(home, ".ssh", "id_rsa")) is True
        assert is_path_denied(os.path.join(home, ".hermes", ".env")) is True
        assert is_path_denied(os.path.join(home, ".hermes", "config.yaml")) is True
        assert is_path_denied(os.path.join(home, ".netrc")) is True

    def test_prefixes(self):
        home = str(Path.home())
        assert is_path_denied(os.path.join(home, ".ssh", "known_hosts")) is True
        assert is_path_denied(os.path.join(home, ".aws", "config")) is True
        assert is_path_denied("/etc/sudoers.d/custom") is True

    def test_tilde_expansion(self):
        assert is_path_denied("~/.ssh/authorized_keys") is True
        assert is_path_denied("~/.hermes/config.yaml") is True

    def test_allowed_paths(self):
        assert is_path_denied("/tmp/safe.txt") is False
        assert is_path_denied("project/main.py") is False
        # config.yaml is blocked, but other files in .hermes (like logs) might be allowed
        # depending on whether they match a prefix. Currently .hermes is NOT a prefix.
        assert is_path_denied(os.path.join(str(Path.home()), ".hermes", "session.db")) is False

# =========================================================================
# Tool-level blocking
# =========================================================================

@pytest.fixture()
def mock_env():
    env = MagicMock()
    env.cwd = "/app"
    env.execute.return_value = {"output": "", "returncode": 0}
    return env

@pytest.fixture()
def file_ops(mock_env):
    return ShellFileOperations(mock_env)

class TestToolBlocking:
    def test_read_file_blocked(self, file_ops):
        res = file_ops.read_file("/etc/shadow")
        assert res.error is not None
        assert "Read denied" in res.error

    def test_write_file_blocked(self, file_ops):
        res = file_ops.write_file("/etc/shadow", "data")
        assert res.error is not None
        assert "Write denied" in res.error

    def test_search_blocked(self, file_ops):
        res = file_ops.search("pattern", path="/etc/shadow")
        assert res.error is not None
        assert "Search denied" in res.error

    def test_patch_replace_blocked(self, file_ops):
        res = file_ops.patch_replace("/etc/shadow", "old", "new")
        assert res.error is not None
        assert "Write denied" in res.error

    @pytest.mark.asyncio
    async def test_vision_analyze_blocked(self):
        # We need to mock is_interrupted to not fail
        with patch("tools.interrupt.is_interrupted", return_value=False):
            res_json = await vision_analyze_tool("/etc/shadow", "what is this?")
            res = json.loads(res_json)
            assert res["success"] is False
            assert "Access denied" in res["error"]

    def test_patch_delete_blocked(self, file_ops):
        op = PatchOperation(operation=OperationType.DELETE, file_path="/etc/shadow")
        success, msg = _apply_delete(op, file_ops)
        assert success is False
        assert "Delete denied" in msg

    def test_patch_move_blocked_source(self, file_ops):
        op = PatchOperation(operation=OperationType.MOVE, file_path="/etc/shadow", new_path="/tmp/shadow")
        success, msg = _apply_move(op, file_ops)
        assert success is False
        assert "Move denied" in msg
        assert "source" in msg

    def test_patch_move_blocked_dest(self, file_ops):
        op = PatchOperation(operation=OperationType.MOVE, file_path="/tmp/safe", new_path="/etc/shadow")
        success, msg = _apply_move(op, file_ops)
        assert success is False
        assert "Move denied" in msg
        assert "destination" in msg

    def test_transcription_blocked(self):
        res = _validate_audio_file("/etc/shadow")
        assert res is not None
        assert res["success"] is False
        assert "Access denied" in res["error"]
