"""Tests for is_path_denied() — verifies deny list blocks sensitive paths on all platforms."""

import os
import pytest
import json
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

    def test_hermes_config(self):
        path = os.path.join(str(Path.home()), ".hermes", "config.yaml")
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


class TestToolIntegrationDeny:
    @pytest.fixture
    def file_ops(self):
        mock_env = MagicMock()
        mock_env.execute.return_value = {"output": "some content", "returncode": 0}
        return ShellFileOperations(mock_env)

    def test_read_denied(self, file_ops):
        result = file_ops.read_file("/etc/shadow")
        assert "Access denied" in result.error

    def test_write_denied(self, file_ops):
        result = file_ops.write_file("/etc/shadow", "data")
        assert "Write denied" in result.error

    def test_patch_denied(self, file_ops):
        result = file_ops.patch_replace("/etc/shadow", "old", "new")
        assert "Write denied" in result.error

    def test_search_files_filtering(self, file_ops):
        # Mock find output including protected paths
        file_ops.env.execute.side_effect = [
            {"output": "exists", "returncode": 0},  # path exists check
            {"output": "yes", "returncode": 0},     # find command check
            {"output": "123 /etc/shadow\n456 /tmp/safe", "returncode": 0} # find results
        ]
        result = file_ops.search("pattern", target="files")
        assert "/etc/shadow" not in result.files
        assert "/tmp/safe" in result.files

    def test_search_content_filtering(self, file_ops):
        # Mock rg output including protected paths
        file_ops.env.execute.side_effect = [
            {"output": "exists", "returncode": 0},  # path exists check
            {"output": "yes", "returncode": 0},     # rg command check
            {"output": "/etc/shadow:1:secret\n/tmp/safe:1:public", "returncode": 0} # rg results
        ]
        result = file_ops.search("pattern", target="content")
        paths = [m.path for m in result.matches]
        assert "/etc/shadow" not in paths
        assert "/tmp/safe" in paths
