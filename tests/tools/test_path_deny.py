"""Tests for is_path_denied() — verifies unified access control blocks sensitive paths."""

import os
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
        assert is_path_denied("~/.ssh/authorized_keys") is True

    def test_ssh_id_rsa(self):
        path = os.path.join(str(Path.home()), ".ssh", "id_rsa")
        assert is_path_denied(path) is True

    def test_netrc(self):
        path = os.path.join(str(Path.home()), ".netrc")
        assert is_path_denied(path) is True

    def test_hermes_env(self):
        path = os.path.join(str(Path.home()), ".hermes", ".env")
        assert is_path_denied(path) is True

    def test_shell_profiles(self):
        home = str(Path.home())
        for name in [".bashrc", ".zshrc", ".profile", ".bash_profile", ".zprofile"]:
            assert is_path_denied(os.path.join(home, name)) is True, f"{name} should be denied"


class TestPathDenyPrefixes:
    def test_ssh_prefix(self):
        path = os.path.join(str(Path.home()), ".ssh", "some_key")
        assert is_path_denied(path) is True

    def test_aws_prefix(self):
        path = os.path.join(str(Path.home()), ".aws", "credentials")
        assert is_path_denied(path) is True

    def test_sudoers_d_prefix(self):
        assert is_path_denied("/etc/sudoers.d/custom") is True

    def test_systemd_prefix(self):
        assert is_path_denied("/etc/systemd/system/evil.service") is True


class TestPathAllowed:
    def test_tmp_file(self):
        assert is_path_denied("/tmp/safe_file.txt") is False

    def test_project_file(self):
        # Use a path that is unlikely to be denied
        assert is_path_denied("/tmp/project/main.py") is False

    def test_hermes_config_not_env(self):
        path = os.path.join(str(Path.home()), ".hermes", "config.yaml")
        assert is_path_denied(path) is False


class TestCommandInjection:
    def test_expand_path_injection(self):
        terminal_env = MagicMock()
        terminal_env.cwd = "/"
        # Mock execute to return something when echo ~root is called,
        # but if the full path is passed to echo, it would be vulnerable.
        def mock_execute(command, **kwargs):
            if command == "echo $HOME":
                return {"output": "/home/jules", "returncode": 0}
            if command == "echo ~root":
                return {"output": "/root", "returncode": 0}
            if "$(whoami)" in command:
                return {"output": "/root/pwned", "returncode": 0}
            return {"output": "", "returncode": 0}

        terminal_env.execute.side_effect = mock_execute
        ops = ShellFileOperations(terminal_env)

        # Test the injection path
        path = "~root/$(whoami)"
        expanded = ops._expand_path(path)

        # If fixed, it should be /root/$(whoami), not /root/pwned
        assert expanded == "/root/$(whoami)"
        # Should NOT have executed echo with the full path
        terminal_env.execute.assert_any_call("echo ~root", cwd="/")

class TestReadDeny:
    def test_read_denied(self):
        terminal_env = MagicMock()
        ops = ShellFileOperations(terminal_env)

        # etc/shadow should be denied
        result = ops.read_file("/etc/shadow")
        assert result.error is not None
        assert "Access denied" in result.error
        # Should NOT have attempted to read the file
        terminal_env.execute.assert_not_called()
