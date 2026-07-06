"""Tests for Unified Path Access Control — verifies blocking sensitive paths for all file operations."""

import os
import pytest
import json
from pathlib import Path
from unittest.mock import MagicMock, patch

from tools.file_operations import is_path_denied, ShellFileOperations

class TestPathDenyLogic:
    def test_exact_paths(self):
        assert is_path_denied("/etc/shadow") is True
        assert is_path_denied("/etc/passwd") is True
        assert is_path_denied("/etc/sudoers") is True
        assert is_path_denied("~/.ssh/authorized_keys") is True

        home = str(Path.home())
        assert is_path_denied(os.path.join(home, ".ssh", "id_rsa")) is True
        assert is_path_denied(os.path.join(home, ".hermes", ".env")) is True

    def test_prefixes(self):
        home = str(Path.home())
        assert is_path_denied(os.path.join(home, ".ssh", "known_hosts")) is True
        assert is_path_denied(os.path.join(home, ".aws", "credentials")) is True
        assert is_path_denied("/etc/sudoers.d/90-cloud-init") is True
        assert is_path_denied("/etc/systemd/system/test.service") is True

    def test_allowed_paths(self):
        assert is_path_denied("/tmp/safe_file.txt") is False
        assert is_path_denied("/home/user/project/main.py") is False

        home = str(Path.home())
        # Test directory prefix confusion (e.g. .ssh-backup should be allowed)
        assert is_path_denied(os.path.join(home, ".ssh-backup")) is False
        assert is_path_denied(os.path.join(home, ".hermes", "config.yaml")) is False

class TestUnifiedAccessIntegration:
    @pytest.fixture
    def mock_ops(self):
        mock_env = MagicMock()
        # Default mock return values
        mock_env.execute.return_value = {"output": "content", "returncode": 0}
        return ShellFileOperations(mock_env)

    def test_read_file_blocked(self, mock_ops):
        path = os.path.expanduser("~/.ssh/id_rsa")
        result = mock_ops.read_file(path)
        assert result.error is not None
        assert "Read denied" in result.error

    def test_write_file_blocked(self, mock_ops):
        path = os.path.expanduser("~/.ssh/id_rsa")
        result = mock_ops.write_file(path, "new content")
        assert result.error is not None
        assert "Write denied" in result.error

    def test_patch_replace_blocked(self, mock_ops):
        path = os.path.expanduser("~/.ssh/id_rsa")
        result = mock_ops.patch_replace(path, "old", "new")
        assert result.error is not None
        assert "Write denied" in result.error

    def test_search_blocked(self, mock_ops):
        path = os.path.expanduser("~/.ssh")
        result = mock_ops.search("pattern", path=path)
        assert result.error is not None
        assert "Search denied" in result.error

    def test_expand_path_injection_fix(self, mock_ops):
        # Verification of step 1 fix
        username = "testuser"
        payload = f"~{username}/$(echo INJECTED)"

        mock_ops.env.execute.return_value = {"output": f"/home/{username}", "returncode": 0}
        expanded = mock_ops._expand_path(payload)

        assert expanded == f"/home/{username}/$(echo INJECTED)"
        # The expansion call should only have targeted the ~username
        args, _ = mock_ops.env.execute.call_args
        assert f"echo ~{username}" in args[0]
        assert "INJECTED" not in args[0]
