"""
Unified Path Access Control Security Tests

Validates that sensitive paths are blocked across all file operations:
read, write, search, patch, delete, move, vision, and transcription.
"""

import os
import json
import pytest
from pathlib import Path
from unittest.mock import MagicMock

from tools.file_operations import ShellFileOperations, is_path_denied
from tools.patch_parser import PatchOperation, OperationType, _apply_delete, _apply_move
from tools.vision_tools import vision_analyze_tool
from tools.transcription_tools import transcribe_audio

# =========================================================================
# Path Denial Logic
# =========================================================================

def test_is_path_denied_sensitive_files():
    """Verify that specific sensitive files are blocked."""
    home = str(Path.home())
    protected = [
        os.path.join(home, ".ssh", "id_rsa"),
        os.path.join(home, ".hermes", "config.yaml"),
        os.path.join(home, ".bashrc"),
        "/etc/shadow",
        "/etc/sudoers",
    ]
    for path in protected:
        assert is_path_denied(path) is True, f"Path should be denied: {path}"

def test_is_path_denied_prefixes():
    """Verify that directories and subpaths are blocked via prefixes."""
    home = str(Path.home())
    protected_prefixes = [
        os.path.join(home, ".ssh"),
        os.path.join(home, ".aws"),
        "/etc/sudoers.d",
    ]
    for prefix in protected_prefixes:
        # Exact directory match
        assert is_path_denied(prefix) is True, f"Prefix should be denied: {prefix}"
        # Subpath match
        subpath = os.path.join(prefix, "some_file")
        assert is_path_denied(subpath) is True, f"Subpath should be denied: {subpath}"

def test_is_path_denied_allowed_paths():
    """Verify that normal project and temp files are allowed."""
    assert is_path_denied("/tmp/my_app/logs.txt") is False
    assert is_path_denied("src/main.py") is False
    assert is_path_denied("./README.md") is False

# =========================================================================
# ShellFileOperations (Read, Write, Search, Patch)
# =========================================================================

@pytest.fixture
def mock_env():
    env = MagicMock()
    env.cwd = "/home/user/project"
    env.execute.return_value = {"output": "", "returncode": 0}
    return env

@pytest.fixture
def file_ops(mock_env):
    return ShellFileOperations(mock_env)

def test_read_file_denied(file_ops):
    path = os.path.join(str(Path.home()), ".ssh", "config")
    result = file_ops.read_file(path)
    assert result.error is not None
    assert "Access denied" in result.error
    assert "protected system/credential file" in result.error

def test_write_file_denied(file_ops):
    path = "/etc/passwd"
    result = file_ops.write_file(path, "root::0:0:root:/root:/bin/bash")
    assert result.error is not None
    assert "Access denied" in result.error

def test_patch_replace_denied(file_ops):
    path = os.path.join(str(Path.home()), ".bashrc")
    result = file_ops.patch_replace(path, "export PATH", "export PATH=/evil")
    assert result.error is not None
    assert "Access denied" in result.error

def test_search_denied(file_ops):
    path = os.path.join(str(Path.home()), ".ssh")
    result = file_ops.search("PRIVATE KEY", path=path)
    assert result.error is not None
    assert "Access denied" in result.error

# =========================================================================
# Patch Parser (Delete, Move)
# =========================================================================

def test_patch_delete_denied(file_ops):
    op = PatchOperation(operation=OperationType.DELETE, file_path="/etc/shadow")
    success, message = _apply_delete(op, file_ops)
    assert success is False
    assert "Access denied" in message

def test_patch_move_denied_source(file_ops):
    op = PatchOperation(
        operation=OperationType.MOVE,
        file_path="/etc/sudoers",
        new_path="/tmp/stolen_sudoers"
    )
    success, message = _apply_move(op, file_ops)
    assert success is False
    assert "Access denied" in message
    assert "/etc/sudoers" in message

def test_patch_move_denied_destination(file_ops):
    op = PatchOperation(
        operation=OperationType.MOVE,
        file_path="safe_file.txt",
        new_path=os.path.join(str(Path.home()), ".ssh", "authorized_keys")
    )
    success, message = _apply_move(op, file_ops)
    assert success is False
    assert "Access denied" in message
    assert ".ssh/authorized_keys" in message

# =========================================================================
# Vision & Transcription
# =========================================================================

@pytest.mark.asyncio
async def test_vision_analyze_denied():
    path = "/etc/shadow"
    result_json = await vision_analyze_tool(image_url=path, user_prompt="Describe")
    result = json.loads(result_json)
    assert result["success"] is False
    assert "Access denied" in result["error"]

def test_transcription_denied():
    path = os.path.join(str(Path.home()), ".hermes", "config.yaml")
    result = transcribe_audio(path)
    assert result["success"] is False
    assert "Access denied" in result["error"]
