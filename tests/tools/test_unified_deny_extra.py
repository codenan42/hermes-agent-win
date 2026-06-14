import pytest
import json
import os
from unittest.mock import MagicMock, patch
from tools.vision_tools import vision_analyze_tool
from tools.transcription_tools import transcribe_audio
from tools.patch_parser import parse_v4a_patch, apply_v4a_operations

@pytest.mark.asyncio
async def test_vision_analyze_denied_path():
    with patch('tools.vision_tools.async_call_llm') as mock_llm:
        # Protected path
        denied_path = os.path.expanduser("~/.ssh/id_rsa")
        result_json = await vision_analyze_tool(denied_path, "what is this?")
        result = json.loads(result_json)
        assert result["success"] is False
        assert "Access denied" in result["error"]
        mock_llm.assert_not_called()

def test_transcribe_audio_denied_path():
    denied_path = os.path.expanduser("~/.hermes/.env")
    result = transcribe_audio(denied_path)
    assert result["success"] is False
    assert "Access denied" in result["error"]

def test_patch_parser_delete_denied_path():
    patch_content = f"""*** Begin Patch
*** Delete File: {os.path.expanduser("~/.ssh/authorized_keys")}
*** End Patch"""
    ops, error = parse_v4a_patch(patch_content)
    assert not error

    file_ops = MagicMock()
    # Mocking is_path_denied if needed, but it should be called via localized import in patch_parser
    from tools.patch_parser import apply_v4a_operations
    result = apply_v4a_operations(ops, file_ops)

    assert result.success is False
    assert "Access denied" in result.error
    file_ops.read_file.assert_not_called()

def test_patch_parser_move_denied_path():
    # Denied source
    patch_content = f"""*** Begin Patch
*** Move File: {os.path.expanduser("~/.ssh/id_rsa")} -> /tmp/leaked_key
*** End Patch"""
    ops, error = parse_v4a_patch(patch_content)
    file_ops = MagicMock()
    result = apply_v4a_operations(ops, file_ops)
    assert result.success is False
    assert "Access denied" in result.error

    # Denied destination
    patch_content = f"""*** Begin Patch
*** Move File: /tmp/normal_file -> {os.path.expanduser("~/.ssh/config")}
*** End Patch"""
    ops, error = parse_v4a_patch(patch_content)
    result = apply_v4a_operations(ops, file_ops)
    assert result.success is False
    assert "Access denied" in result.error
