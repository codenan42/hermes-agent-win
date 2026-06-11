
import os
import pytest
from pathlib import Path
from tools.file_operations import ShellFileOperations, is_path_denied

class FakeEnv:
    def __init__(self, cwd="/"):
        self.cwd = cwd
    def execute(self, command, cwd=None, **kwargs):
        return {"output": "fake output", "returncode": 0}

@pytest.fixture
def file_ops():
    return ShellFileOperations(FakeEnv())

def test_is_path_denied():
    home = str(Path.home())
    assert is_path_denied(os.path.join(home, ".ssh/id_rsa")) is True
    assert is_path_denied(os.path.join(home, ".hermes/config.yaml")) is True
    assert is_path_denied("/etc/shadow") is True
    assert is_path_denied("/etc/sudoers.d/any") is True
    assert is_path_denied("/tmp/safe.txt") is False

def test_read_file_denied(file_ops):
    home = str(Path.home())
    path = os.path.join(home, ".ssh/id_rsa")
    result = file_ops.read_file(path)
    assert "Read denied" in result.error
    assert result.content == ""

def test_write_file_denied(file_ops):
    home = str(Path.home())
    path = os.path.join(home, ".hermes/config.yaml")
    result = file_ops.write_file(path, "new content")
    assert "Write denied" in result.error

def test_search_denied(file_ops):
    path = "/etc/shadow"
    result = file_ops.search("pattern", path=path)
    assert "Search denied" in result.error
    assert result.total_count == 0

def test_patch_replace_denied(file_ops):
    path = "/etc/passwd"
    result = file_ops.patch_replace(path, "old", "new")
    assert "Write denied" in result.error

def test_patch_parser_delete_denied():
    from tools.patch_parser import _apply_delete, PatchOperation, OperationType
    op = PatchOperation(operation=OperationType.DELETE, file_path="/etc/shadow")
    success, message = _apply_delete(op, FakeEnv())
    assert success is False
    assert "Delete denied" in message

def test_patch_parser_move_denied():
    from tools.patch_parser import _apply_move, PatchOperation, OperationType
    op = PatchOperation(operation=OperationType.MOVE, file_path="/etc/shadow", new_path="/tmp/shadow_copy")
    success, message = _apply_move(op, FakeEnv())
    assert success is False
    assert "Move denied" in message

@pytest.mark.asyncio
async def test_vision_analyze_denied():
    from tools.vision_tools import vision_analyze_tool
    import json
    # Use a real file that exists to trigger the is_file() check, but it's sensitive
    home = str(Path.home())
    path = os.path.join(home, ".ssh/config")
    # Ensure it exists for the test if possible, or mock Path.is_file
    # For now, let's just test that IF it were a file, it would be denied.

    import unittest.mock as mock
    with mock.patch("tools.vision_tools.Path.is_file", return_value=True):
        result_json = await vision_analyze_tool(path, "what is this?")
        result = json.loads(result_json)
        assert result["success"] is False
        assert "Access denied" in result["error"]
