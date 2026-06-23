"""Tests for is_path_denied() — verifies deny list blocks sensitive paths on all platforms."""

import os
import json
import pytest
from pathlib import Path
from unittest.mock import MagicMock

from tools.file_operations import is_path_denied, ShellFileOperations
from tools.vision_tools import vision_analyze_tool
from tools.transcription_tools import transcribe_audio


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


class TestUnifiedAccessControl:
    @pytest.fixture
    def mock_env(self):
        env = MagicMock()
        env.execute.return_value = {"output": "exists", "returncode": 0}
        return env

    def test_read_denied(self, mock_env):
        ops = ShellFileOperations(mock_env)
        path = os.path.join(str(Path.home()), ".hermes", "config.yaml")
        result = ops.read_file(path)
        assert "Access denied" in result.error

    def test_write_denied(self, mock_env):
        ops = ShellFileOperations(mock_env)
        path = os.path.join(str(Path.home()), ".hermes", "config.yaml")
        result = ops.write_file(path, "content")
        assert "Access denied" in result.error

    def test_search_denied(self, mock_env):
        ops = ShellFileOperations(mock_env)
        path = os.path.join(str(Path.home()), ".hermes", "config.yaml")
        result = ops.search("pattern", path=path)
        assert "Access denied" in result.error

    @pytest.mark.asyncio
    async def test_vision_analyze_denied(self, tmp_path):
        # Create a "denied" file path (doesn't need to exist on disk for the check)
        denied_path = os.path.join(str(Path.home()), ".hermes", "config.yaml")

        # We need to mock Path.is_file to return True for our denied path
        # to trigger the local file path logic in vision_analyze_tool
        from unittest.mock import patch
        with patch("pathlib.Path.is_file", return_value=True):
            result_json = await vision_analyze_tool(denied_path, "prompt")
            result = json.loads(result_json)
            assert result["success"] is False
            assert "Access denied" in result["error"]

    def test_transcribe_audio_denied(self):
        denied_path = os.path.join(str(Path.home()), ".hermes", "config.yaml")
        result = transcribe_audio(denied_path)
        assert result["success"] is False
        assert "Access denied" in result["error"]
