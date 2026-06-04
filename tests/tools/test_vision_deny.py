import pytest
import json
import os
from unittest.mock import patch, MagicMock
from tools.vision_tools import vision_analyze_tool

@pytest.mark.asyncio
async def test_vision_analyze_denied_local_path():
    # Use a path that is definitely denied, like /etc/shadow
    denied_path = "/etc/shadow"

    # Mock Path.is_file to return True so it enters the local path logic
    with patch("pathlib.Path.is_file", return_value=True):
        # Mock Path.stat for image_url check (if any)
        with patch("pathlib.Path.stat", return_value=MagicMock(st_size=100)):
            result_json = await vision_analyze_tool(denied_path, "What is in this image?")
            result = json.loads(result_json)

            assert result["success"] is False
            assert "Access denied" in result["error"]
            assert "protected system/credential file" in result["error"]

@pytest.mark.asyncio
async def test_vision_analyze_allowed_local_path():
    # Use a path that is allowed
    allowed_path = "/tmp/allowed_image.jpg"

    with patch("pathlib.Path.is_file", return_value=True):
        with patch("pathlib.Path.stat", return_value=MagicMock(st_size=100)):
            # Mock _image_to_base64_data_url to avoid reading a non-existent file
            with patch("tools.vision_tools._image_to_base64_data_url", return_value="data:image/jpeg;base64,abc"):
                # Mock async_call_llm to avoid actual API call
                mock_response = MagicMock()
                mock_response.choices[0].message.content = "Analysis result"
                with patch("tools.vision_tools.async_call_llm", return_value=mock_response):
                    result_json = await vision_analyze_tool(allowed_path, "What is in this image?")
                    result = json.loads(result_json)

                    assert result["success"] is True
                    assert result["analysis"] == "Analysis result"
