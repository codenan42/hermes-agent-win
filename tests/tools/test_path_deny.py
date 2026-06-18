import pytest
import json
import os
from pathlib import Path
from unittest.mock import MagicMock
from tools.file_operations import is_path_denied, ShellFileOperations
from tools.patch_parser import apply_v4a_operations, PatchOperation, OperationType
from tools.vision_tools import vision_analyze_tool
from tools.transcription_tools import _validate_audio_file

class TestUnifiedPathDeny:
    @pytest.fixture()
    def mock_env(self):
        env = MagicMock()
        env.cwd = "/"
        env.execute.return_value = {"output": "", "returncode": 0}
        return env

    @pytest.fixture()
    def file_ops(self, mock_env):
        return ShellFileOperations(mock_env)

    def test_file_ops_read_denied(self, file_ops):
        path = os.path.join(str(Path.home()), ".ssh", "id_rsa")
        result = file_ops.read_file(path)
        assert result.error is not None
        assert "denied" in result.error

    def test_file_ops_write_denied(self, file_ops):
        path = os.path.join(str(Path.home()), ".ssh", "authorized_keys")
        result = file_ops.write_file(path, "content")
        assert result.error is not None
        assert "denied" in result.error

    def test_file_ops_search_denied(self, file_ops):
        path = os.path.join(str(Path.home()), ".ssh")
        result = file_ops.search("pattern", path=path)
        assert result.error is not None
        assert "denied" in result.error

    def test_patch_parser_delete_denied(self, file_ops):
        path = os.path.join(str(Path.home()), ".ssh", "id_rsa")
        op = PatchOperation(operation=OperationType.DELETE, file_path=path)
        result = apply_v4a_operations([op], file_ops)
        assert result.success is False
        assert "denied" in result.error.lower()

    def test_patch_parser_move_denied_source(self, file_ops):
        src = os.path.join(str(Path.home()), ".ssh", "id_rsa")
        dst = "/tmp/stolen_key"
        op = PatchOperation(operation=OperationType.MOVE, file_path=src, new_path=dst)
        result = apply_v4a_operations([op], file_ops)
        assert result.success is False
        assert "denied" in result.error.lower()

    def test_patch_parser_move_denied_dest(self, file_ops):
        src = "/tmp/safe_file"
        dst = os.path.join(str(Path.home()), ".ssh", "authorized_keys")
        op = PatchOperation(operation=OperationType.MOVE, file_path=src, new_path=dst)
        result = apply_v4a_operations([op], file_ops)
        assert result.success is False
        assert "denied" in result.error.lower()

    @pytest.mark.asyncio
    async def test_vision_tool_denied(self):
        path = os.path.join(str(Path.home()), ".ssh", "id_rsa")
        result_json = await vision_analyze_tool(path, "what is this?")
        result = json.loads(result_json)
        assert result["success"] is False
        assert "denied" in result["error"].lower()

    def test_transcription_tool_denied(self):
        path = os.path.join(str(Path.home()), ".ssh", "id_rsa")
        result = _validate_audio_file(path)
        assert result["success"] is False
        assert "denied" in result["error"].lower()

    def test_hermes_config_denied(self, file_ops):
        path = os.path.join(str(Path.home()), ".hermes", "config.yaml")
        result = file_ops.read_file(path)
        assert result.error is not None
        assert "denied" in result.error.lower()
