"""Tests for is_path_denied() — verifies unified path access control blocks sensitive paths on all platforms."""

import os
import json
import pytest
from pathlib import Path
from unittest.mock import MagicMock

from tools.file_operations import is_path_denied, ShellFileOperations


class TestPathDenyExactPaths:
    def test_etc_shadow(self):
        assert is_path_denied("/etc/shadow") is True

    def test_etc_passwd(self):
        assert is_path_denied("/etc/passwd") is True

    def test_etc_sudoers(self):
        assert is_path_denied("/etc/sudoers") is True

    def test_ssh_authorized_keys(self):
        # expanduser handles ~
        assert is_path_denied("~/.ssh/authorized_keys") is True

    def test_hermes_config(self):
        assert is_path_denied("~/.hermes/config.yaml") is True

    def test_hermes_env(self):
        assert is_path_denied("~/.hermes/.env") is True

    def test_shell_profiles(self):
        home = str(Path.home())
        for name in [".bashrc", ".zshrc", ".profile", ".bash_profile", ".zprofile"]:
            assert is_path_denied(os.path.join(home, name)) is True, f"{name} should be denied"


class TestPathDenyPrefixes:
    def test_ssh_prefix(self):
        assert is_path_denied("~/.ssh/some_key") is True

    def test_aws_prefix(self):
        assert is_path_denied("~/.aws/credentials") is True

    def test_sudoers_d_prefix(self):
        assert is_path_denied("/etc/sudoers.d/custom") is True

    def test_exact_prefix_denied(self):
        # The directory itself should be denied if it's in prefixes
        assert is_path_denied("~/.ssh") is True


class TestPathAllowed:
    def test_tmp_file(self):
        assert is_path_denied("/tmp/safe_file.txt") is False

    def test_project_file(self):
        assert is_path_denied("/home/user/project/main.py") is False


class TestShellFileOperationsIntegration:
    @pytest.fixture
    def file_ops(self):
        mock_env = MagicMock()
        # Mock execute to return some basic success
        mock_env.execute.return_value = {"output": "123", "returncode": 0}
        return ShellFileOperations(mock_env)

    def test_read_file_denied(self, file_ops):
        result = file_ops.read_file("/etc/shadow")
        assert result.error is not None
        assert "Read denied" in result.error
        file_ops.env.execute.assert_not_called()

    def test_write_file_denied(self, file_ops):
        result = file_ops.write_file("/etc/shadow", "data")
        assert result.error is not None
        assert "Write denied" in result.error
        file_ops.env.execute.assert_not_called()

    def test_patch_replace_denied(self, file_ops):
        result = file_ops.patch_replace("/etc/shadow", "old", "new")
        assert result.error is not None
        assert "Write denied" in result.error
        file_ops.env.execute.assert_not_called()

    def test_search_files_filtered(self, file_ops):
        # Simulate find available
        file_ops._command_cache['find'] = True

        # Mock find output containing both safe and sensitive paths
        # Use absolute system paths to avoid resolution issues with mocked home
        file_ops.env.execute.return_value = {
            "output": "/tmp/app.py\n/etc/shadow\n/etc/sudoers.d/evil",
            "returncode": 0
        }
        result = file_ops.search("pattern", target="files")
        assert "/tmp/app.py" in result.files
        assert "/etc/shadow" not in result.files
        assert "/etc/sudoers.d/evil" not in result.files

    def test_search_content_rg_filtered(self, file_ops):
        # Mock rg output
        # Format: file:line:content
        file_ops.env.execute.return_value = {
            "output": "app.py:1:print('hi')\n/etc/shadow:1:root:x:0:0::/root:/bin/bash",
            "returncode": 0
        }
        # Simulate rg available
        file_ops._command_cache['rg'] = True

        result = file_ops.search("root")
        paths = [m.path for m in result.matches]
        assert "app.py" in paths
        assert "/etc/shadow" not in paths


class TestPatchParserIntegration:
    def test_apply_delete_denied(self):
        from tools.patch_parser import _apply_delete, PatchOperation, OperationType
        mock_file_ops = MagicMock()
        op = PatchOperation(operation=OperationType.DELETE, file_path="/etc/shadow")

        success, message = _apply_delete(op, mock_file_ops)
        assert success is False
        assert "Delete denied" in message
        mock_file_ops.read_file.assert_not_called()

    def test_apply_move_denied_source(self):
        from tools.patch_parser import _apply_move, PatchOperation, OperationType
        mock_file_ops = MagicMock()
        op = PatchOperation(operation=OperationType.MOVE, file_path="/etc/shadow", new_path="/tmp/leak")

        success, message = _apply_move(op, mock_file_ops)
        assert success is False
        assert "Move denied (source)" in message
        mock_file_ops._exec.assert_not_called()

    def test_apply_move_denied_dest(self):
        from tools.patch_parser import _apply_move, PatchOperation, OperationType
        mock_file_ops = MagicMock()
        op = PatchOperation(operation=OperationType.MOVE, file_path="/tmp/safe", new_path="/etc/shadow")

        success, message = _apply_move(op, mock_file_ops)
        assert success is False
        assert "Move denied (destination)" in message
        mock_file_ops._exec.assert_not_called()


class TestVisionToolsIntegration:
    @pytest.mark.asyncio
    async def test_vision_analyze_denied(self):
        from tools.vision_tools import vision_analyze_tool

        result_json = await vision_analyze_tool("/etc/shadow", "what is this?")
        result = json.loads(result_json)

        assert result["success"] is False
        assert "Access denied" in result["error"]
        assert "protected system/credential file" in result["analysis"]
