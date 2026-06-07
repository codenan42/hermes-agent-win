"""Tests for Unified Path Access Control — read, write, search, delete, and vision."""

import os
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch
import json

from tools.file_operations import (
    is_path_denied,
    PATH_DENIED_PATHS,
    PATH_DENIED_PREFIXES,
    ShellFileOperations,
)
from tools.vision_tools import vision_analyze_tool
from tools.patch_parser import _apply_delete, _apply_move, PatchOperation, OperationType

# =========================================================================
# Core is_path_denied tests
# =========================================================================

class TestIsPathDenied:
    def test_ssh_keys_denied(self):
        home = str(Path.home())
        assert is_path_denied(os.path.join(home, ".ssh", "id_rsa")) is True
        assert is_path_denied("~/.ssh/id_ed25519") is True

    def test_hermes_config_denied(self):
        home = str(Path.home())
        assert is_path_denied(os.path.join(home, ".hermes", "config.yaml")) is True
        assert is_path_denied("~/.hermes/config.yaml") is True
        assert is_path_denied("~/.hermes/.env") is True

    def test_shell_profiles_denied(self):
        assert is_path_denied("~/.bashrc") is True
        assert is_path_denied("~/.zshrc") is True

    def test_system_files_denied(self):
        assert is_path_denied("/etc/shadow") is True
        assert is_path_denied("/etc/sudoers") is True
        assert is_path_denied("/etc/sudoers.d/some_file") is True

    def test_normal_files_allowed(self, tmp_path):
        assert is_path_denied(str(tmp_path / "project" / "main.py")) is False
        assert is_path_denied("README.md") is False

    def test_fail_closed_on_error(self):
        # Mock os.path.realpath to raise an exception
        with patch("os.path.realpath", side_effect=Exception("Simulated error")):
            assert is_path_denied("/any/path") is True

# =========================================================================
# ShellFileOperations integration tests
# =========================================================================

@pytest.fixture
def mock_env():
    env = MagicMock()
    env.cwd = "/home/jules/project"
    env.execute.return_value = {"output": "", "returncode": 0}
    return env

@pytest.fixture
def file_ops(mock_env):
    return ShellFileOperations(mock_env)

class TestShellFileOpsPathDenial:
    def test_read_denied(self, file_ops):
        result = file_ops.read_file("~/.ssh/id_rsa")
        assert result.error is not None
        assert "Read denied" in result.error

    def test_write_denied(self, file_ops):
        result = file_ops.write_file("~/.bashrc", "alias evil='rm -rf /'")
        assert result.error is not None
        assert "Write denied" in result.error

    def test_patch_denied(self, file_ops):
        result = file_ops.patch_replace("/etc/shadow", "old", "new")
        assert result.error is not None
        assert "Write denied" in result.error

    def test_search_denied(self, file_ops):
        result = file_ops.search("pattern", path="/etc/sudoers.d")
        assert result.error is not None
        assert "Search denied" in result.error

# =========================================================================
# vision_analyze integration tests
# =========================================================================

@pytest.mark.asyncio
async def test_vision_analyze_denied():
    # Use a protected path as image_url
    path = "/etc/shadow"
    result_json = await vision_analyze_tool(image_url=path, user_prompt="What's in this file?")
    result = json.loads(result_json)
    assert result["success"] is False
    assert "Access denied" in result["error"]

# =========================================================================
# patch_parser integration tests
# =========================================================================

class TestPatchParserPathDenial:
    def test_apply_delete_denied(self, file_ops):
        op = PatchOperation(operation=OperationType.DELETE, file_path="/etc/passwd")
        success, message = _apply_delete(op, file_ops)
        assert success is False
        assert "Delete denied" in message

    def test_apply_move_source_denied(self, file_ops):
        op = PatchOperation(
            operation=OperationType.MOVE,
            file_path="/etc/shadow",
            new_path="/tmp/shadow_copy"
        )
        success, message = _apply_move(op, file_ops)
        assert success is False
        assert "Move denied (source)" in message

    def test_apply_move_dest_denied(self, file_ops):
        op = PatchOperation(
            operation=OperationType.MOVE,
            file_path="/tmp/harmless",
            new_path="~/.ssh/authorized_keys"
        )
        success, message = _apply_move(op, file_ops)
        assert success is False
        assert "Move denied (destination)" in message
