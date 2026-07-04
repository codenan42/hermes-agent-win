"""Tests for Unified Path Access Control — verifies that all file operations respect the denied paths."""

import os
import pytest
from unittest.mock import MagicMock
from tools.file_operations import ShellFileOperations
from tools.patch_parser import PatchOperation, OperationType, _apply_delete, _apply_move

@pytest.fixture
def mock_env():
    env = MagicMock()
    env.execute.return_value = {"output": "exists", "returncode": 0}
    return env

@pytest.fixture
def file_ops(mock_env):
    return ShellFileOperations(mock_env)

def test_read_file_denied(file_ops):
    path = "/etc/shadow"
    result = file_ops.read_file(path)
    assert "Access denied" in result.error
    assert path in result.error

def test_write_file_denied(file_ops):
    path = "/etc/shadow"
    result = file_ops.write_file(path, "content")
    assert "Access denied" in result.error
    assert path in result.error

def test_search_denied(file_ops):
    path = "/etc/shadow"
    result = file_ops.search("pattern", path=path)
    assert "Access denied" in result.error
    assert path in result.error

def test_patch_replace_denied(file_ops):
    path = "/etc/shadow"
    result = file_ops.patch_replace(path, "old", "new")
    assert "Access denied" in result.error
    assert path in result.error

def test_apply_delete_denied(file_ops):
    path = "/etc/shadow"
    op = PatchOperation(operation=OperationType.DELETE, file_path=path)
    success, message = _apply_delete(op, file_ops)
    assert success is False
    assert "Access denied" in message
    assert path in message

def test_apply_move_source_denied(file_ops):
    src = "/etc/shadow"
    dst = "/tmp/shadow_copy"
    op = PatchOperation(operation=OperationType.MOVE, file_path=src, new_path=dst)
    success, message = _apply_move(op, file_ops)
    assert success is False
    assert "Access denied" in message
    assert src in message

def test_apply_move_dest_denied(file_ops):
    src = "/tmp/safe_file"
    dst = "/etc/shadow"
    op = PatchOperation(operation=OperationType.MOVE, file_path=src, new_path=dst)
    success, message = _apply_move(op, file_ops)
    assert success is False
    assert "Access denied" in message
    assert dst in message
