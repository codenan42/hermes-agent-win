import sys
from unittest.mock import MagicMock

# Mock out heavy dependencies before they are imported via tools/__init__.py
sys.modules["firecrawl"] = MagicMock()
sys.modules["faster_whisper"] = MagicMock()
sys.modules["openai"] = MagicMock()
sys.modules["httpx"] = MagicMock()
sys.modules["agent-browser"] = MagicMock()
sys.modules["browserbase"] = MagicMock()
sys.modules["fal_client"] = MagicMock()
sys.modules["croniter"] = MagicMock()
sys.modules["flask"] = MagicMock()
sys.modules["pydantic"] = MagicMock()
sys.modules["rich"] = MagicMock()
sys.modules["prompt_toolkit"] = MagicMock()
sys.modules["mcp"] = MagicMock()

import os
import pytest
from pathlib import Path
from tools.file_operations import is_path_denied, ShellFileOperations

def test_is_path_denied():
    home = str(Path.home())

    # Exact paths
    assert is_path_denied("/etc/shadow") is True
    assert is_path_denied("/etc/passwd") is True
    assert is_path_denied(os.path.join(home, ".ssh/id_rsa")) is True
    assert is_path_denied("~/.ssh/id_rsa") is True
    assert is_path_denied(os.path.join(home, ".hermes/config.yaml")) is True

    # Prefixes
    assert is_path_denied(os.path.join(home, ".ssh/some_key")) is True
    assert is_path_denied(os.path.join(home, ".aws/credentials")) is True
    assert is_path_denied("/etc/sudoers.d/some_file") is True

    # Allowed
    assert is_path_denied("/tmp/safe.txt") is False
    assert is_path_denied("./main.py") is False

    # Directory itself
    assert is_path_denied(os.path.join(home, ".ssh")) is True
    assert is_path_denied(os.path.join(home, ".ssh/")) is True

def test_shell_ops_integration():
    env = MagicMock()
    def mock_execute(cmd, cwd, **kwargs):
        if "echo $HOME" in cmd:
             return {"output": "/home/jules", "returncode": 0}
        return {"output": "content", "returncode": 0}
    env.execute.side_effect = mock_execute
    ops = ShellFileOperations(env)

    # read_file
    assert ops.read_file("~/.ssh/id_rsa").error is not None
    assert ops.read_file("/etc/shadow").error is not None
    assert ops.read_file("safe.txt").error is None

    # write_file
    assert ops.write_file("~/.ssh/id_rsa", "data").error is not None

    # search
    assert ops.search("pattern", path="~/.ssh").error is not None

if __name__ == "__main__":
    test_is_path_denied()
    test_shell_ops_integration()
    print("All custom tests passed!")
