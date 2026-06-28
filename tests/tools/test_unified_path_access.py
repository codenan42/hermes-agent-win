import os
import pytest
from pathlib import Path
from unittest.mock import MagicMock
from tools.file_operations import ShellFileOperations

@pytest.fixture
def mock_env():
    env = MagicMock()
    # Mock $HOME expansion
    env.execute.side_effect = lambda cmd, cwd=None, **kwargs: \
        {"output": str(Path.home()), "returncode": 0} if cmd == "echo $HOME" else \
        {"output": "", "returncode": 0}
    return env

@pytest.fixture
def file_ops(mock_env):
    return ShellFileOperations(mock_env)

def test_read_denied(file_ops):
    path = os.path.join(str(Path.home()), ".hermes", "config.yaml")
    result = file_ops.read_file(path)
    assert "Read denied" in result.error

def test_write_denied(file_ops):
    path = os.path.join(str(Path.home()), ".ssh", "authorized_keys")
    result = file_ops.write_file(path, "content")
    assert "Write denied" in result.error

def test_search_denied(file_ops):
    path = os.path.join(str(Path.home()), ".aws")
    result = file_ops.search("pattern", path=path)
    assert "Search denied" in result.error

def test_patch_denied(file_ops):
    path = "/etc/shadow"
    result = file_ops.patch_replace(path, "old", "new")
    assert "Write denied" in result.error
