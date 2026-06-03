"""Security tests for unified path access control."""

import os
import pytest
from pathlib import Path
from unittest.mock import MagicMock

from tools.file_operations import ShellFileOperations, is_path_denied


@pytest.fixture
def mock_env():
    env = MagicMock()
    env.execute.return_value = {"output": "dummy content", "returncode": 0}
    env.cwd = "/"
    return env


@pytest.fixture
def file_ops(mock_env):
    return ShellFileOperations(mock_env)


def test_is_path_denied():
    home = str(Path.home())
    # Exact paths
    assert is_path_denied("/etc/shadow") is True
    assert is_path_denied(os.path.join(home, ".ssh/authorized_keys")) is True
    assert is_path_denied(os.path.join(home, ".hermes/config.yaml")) is True

    # Prefixes
    assert is_path_denied(os.path.join(home, ".ssh/id_rsa")) is True
    assert is_path_denied("/etc/sudoers.d/custom") is True

    # Allowed paths
    assert is_path_denied("/tmp/safe.txt") is False
    assert is_path_denied("./main.py") is False


def test_read_file_denied(file_ops):
    result = file_ops.read_file("/etc/shadow")
    assert "Access denied" in result.error


def test_write_file_denied(file_ops):
    result = file_ops.write_file("/etc/shadow", "evil")
    assert "Access denied" in result.error


def test_patch_replace_denied(file_ops):
    result = file_ops.patch_replace("/etc/passwd", "old", "new")
    assert "Access denied" in result.error


def test_search_files_filtering(file_ops, mock_env):
    home = str(Path.home())
    # Ensure find is available
    file_ops._command_cache['find'] = True
    # Mock find output containing both safe and denied paths
    mock_env.execute.return_value = {
        "output": f"123456789.0 /tmp/safe.txt\n987654321.0 {home}/.ssh/id_rsa\n",
        "returncode": 0
    }

    result = file_ops.search("pattern", target="files")
    assert "/tmp/safe.txt" in result.files
    assert any(".ssh/id_rsa" in f for f in result.files) is False


def test_search_content_filtering(file_ops, mock_env):
    home = str(Path.home())
    # Mock rg output
    mock_env.execute.return_value = {
        "output": f"/tmp/safe.txt:1:match\n{home}/.bashrc:10:secret\n",
        "returncode": 0
    }
    # Ensure rg is available
    file_ops._command_cache['rg'] = True

    result = file_ops.search("pattern", target="content")
    assert len(result.matches) == 1
    assert result.matches[0].path == "/tmp/safe.txt"


@pytest.mark.asyncio
async def test_vision_analyze_denied():
    from tools.vision_tools import vision_analyze_tool
    result_json = await vision_analyze_tool("~/.ssh/id_rsa", "what is this?")
    import json
    result = json.loads(result_json)
    assert result["success"] is False
    assert "Access denied" in result["error"]
