"""Tests for Unified Path Access Control — verifies that sensitive paths are blocked for all operations."""

import os
import json
import pytest
from pathlib import Path
from unittest.mock import MagicMock

from tools.file_operations import is_path_denied, ShellFileOperations
from tools.vision_tools import vision_analyze_tool
from tools.transcription_tools import transcribe_audio


class TestPathDenyLogic:
    def test_etc_shadow(self):
        assert is_path_denied("/etc/shadow") is True

    def test_etc_passwd(self):
        assert is_path_denied("/etc/passwd") is True

    def test_hermes_config(self):
        path = os.path.join(str(Path.home()), ".hermes", "config.yaml")
        assert is_path_denied(path) is True

    def test_hermes_env(self):
        path = os.path.join(str(Path.home()), ".hermes", ".env")
        assert is_path_denied(path) is True

    def test_ssh_dir(self):
        path = os.path.join(str(Path.home()), ".ssh", "id_rsa")
        assert is_path_denied(path) is True

    def test_allowed_path(self):
        assert is_path_denied("/tmp/safe_file.txt") is False


class TestShellFileOperationsSecurity:
    @pytest.fixture
    def mock_env(self):
        env = MagicMock()
        env.execute.return_value = {"output": "", "returncode": 0}
        env.cwd = "/"
        return env

    def test_read_file_denied(self, mock_env):
        ops = ShellFileOperations(mock_env)
        path = "/etc/shadow"
        result = ops.read_file(path)
        assert result.error is not None
        assert "Access denied" in result.error
        mock_env.execute.assert_not_called()

    def test_write_file_denied(self, mock_env):
        ops = ShellFileOperations(mock_env)
        path = os.path.join(str(Path.home()), ".hermes", "config.yaml")
        result = ops.write_file(path, "new content")
        assert result.error is not None
        assert "Write denied" in result.error
        mock_env.execute.assert_not_called()

    def test_search_denied(self, mock_env):
        # Mock _has_command to return True for 'rg' to avoid dependency errors
        ops = ShellFileOperations(mock_env)
        ops._command_cache['rg'] = True

        # Using a file inside .ssh which is definitely denied by prefix
        path = os.path.join(str(Path.home()), ".ssh", "config")
        result = ops.search("pattern", path=path)
        assert result.error is not None
        assert "Access denied" in result.error
        # _expand_path and _has_command use _exec, so we check that the
        # core search commands were not executed.
        # The check "test -e" is the first thing after path denial check.
        for call in mock_env.execute.call_args_list:
            assert "test -e" not in call.args[0]


@pytest.mark.asyncio
async def test_vision_tool_denied():
    path = "/etc/shadow"
    result_json = await vision_analyze_tool(path, "what is this?")
    result = json.loads(result_json)
    assert result["success"] is False
    assert "Access denied" in result["error"]


def test_transcription_tool_denied():
    path = os.path.join(str(Path.home()), ".hermes", ".env")
    result = transcribe_audio(path)
    assert result["success"] is False
    assert "Access denied" in result["error"]
