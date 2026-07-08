"""Tests for is_path_denied() — verifies deny list blocks sensitive paths for all operations."""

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

    def test_ssh_id_ed25519(self):
        path = os.path.join(str(Path.home()), ".ssh", "id_ed25519")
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

    def test_package_manager_configs(self):
        home = str(Path.home())
        for name in [".npmrc", ".pypirc", ".pgpass"]:
            assert is_path_denied(os.path.join(home, name)) is True, f"{name} should be denied"


class TestPathDenyPrefixes:
    def test_ssh_prefix(self):
        path = os.path.join(str(Path.home()), ".ssh", "some_key")
        assert is_path_denied(path) is True

    def test_aws_prefix(self):
        path = os.path.join(str(Path.home()), ".aws", "credentials")
        assert is_path_denied(path) is True

    def test_gnupg_prefix(self):
        path = os.path.join(str(Path.home()), ".gnupg", "secring.gpg")
        assert is_path_denied(path) is True

    def test_kube_prefix(self):
        path = os.path.join(str(Path.home()), ".kube", "config")
        assert is_path_denied(path) is True

    def test_sudoers_d_prefix(self):
        assert is_path_denied("/etc/sudoers.d/custom") is True

    def test_systemd_prefix(self):
        assert is_path_denied("/etc/systemd/system/evil.service") is True


class TestPathAllowed:
    def test_tmp_file(self):
        assert is_path_denied("/tmp/safe_file.txt") is False

    def test_project_file(self):
        assert is_path_denied("/home/user/project/main.py") is False

    def test_hermes_config_not_env(self):
        path = os.path.join(str(Path.home()), ".hermes", "config.yaml")
        assert is_path_denied(path) is False


class TestShellOperationsBlocking:
    @pytest.fixture
    def mock_ops(self):
        env = MagicMock()
        env.execute.return_value = {"output": "", "returncode": 0}
        ops = ShellFileOperations(env)
        return ops

    def test_read_file_blocked(self, mock_ops):
        path = "/etc/shadow"
        result = mock_ops.read_file(path)
        assert result.error is not None
        assert "Read denied" in result.error
        # Verify no command was executed
        assert mock_ops.env.execute.call_count == 0

    def test_write_file_blocked(self, mock_ops):
        path = "/etc/shadow"
        result = mock_ops.write_file(path, "content")
        assert result.error is not None
        assert "Write denied" in result.error
        # Verify no command was executed
        assert mock_ops.env.execute.call_count == 0

    def test_search_blocked(self, mock_ops):
        path = "/etc/sudoers.d"
        result = mock_ops.search("pattern", path=path)
        assert result.error is not None
        assert "Search denied" in result.error
        # Verify no command was executed
        assert mock_ops.env.execute.call_count == 0
