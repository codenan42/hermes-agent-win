import pytest
from unittest.mock import MagicMock
from tools.file_operations import ShellFileOperations, ReadResult, SearchResult

@pytest.fixture
def mock_env():
    env = MagicMock()
    env.execute.return_value = {"output": "some output", "returncode": 0}
    env.cwd = "/"
    return env

def test_read_file_denied(mock_env):
    ops = ShellFileOperations(mock_env)
    # /etc/shadow is in PATH_DENIED_PATHS
    result = ops.read_file("/etc/shadow")
    assert isinstance(result, ReadResult)
    assert "Access denied" in result.error
    mock_env.execute.assert_not_called()

def test_search_denied(mock_env):
    ops = ShellFileOperations(mock_env)
    result = ops.search("pattern", path="/etc/shadow")
    assert isinstance(result, SearchResult)
    assert "Access denied" in result.error
    mock_env.execute.assert_not_called()

def test_read_file_allowed(mock_env):
    ops = ShellFileOperations(mock_env)
    # Mocking necessary calls for read_file
    mock_env.execute.side_effect = [
        {"output": "100", "returncode": 0},    # wc -c
        {"output": "sample content", "returncode": 0}, # head -c 1000
        {"output": "line 1\nline 2", "returncode": 0}, # sed
        {"output": "2", "returncode": 0},      # wc -l
    ]
    result = ops.read_file("/tmp/allowed.txt")
    assert result.error is None
    assert "line 1" in result.content
