"""Anthropic prompt caching (system_and_3 strategy).

Reduces input token costs by ~75% on multi-turn conversations by caching
the conversation prefix. Uses 4 cache_control breakpoints (Anthropic max):
  1. System prompt (stable across all turns)
  2-4. Last 3 non-system messages (rolling window)

Pure functions -- no class state, no AIAgent dependency.
"""

import copy
from typing import Any, Dict, List


def _apply_cache_marker(msg: dict, cache_marker: dict) -> None:
    """Add cache_control to a single message, handling all format variations.

    Assumes msg is a shallow copy and can be modified. If content is a list
    or dict that needs modification, it must also be shallow copied.
    """
    role = msg.get("role", "")
    content = msg.get("content")

    if role == "tool":
        msg["cache_control"] = cache_marker
        return

    if content is None or content == "":
        msg["cache_control"] = cache_marker
        return

    if isinstance(content, str):
        # Safe to replace reference in shallow-copied msg
        msg["content"] = [
            {"type": "text", "text": content, "cache_control": cache_marker}
        ]
        return

    if isinstance(content, list) and content:
        # Shallow copy list to avoid modifying original
        msg["content"] = list(content)
        last = msg["content"][-1]
        if isinstance(last, dict):
            # Shallow copy last content block to avoid modifying original
            msg["content"][-1] = last.copy()
            msg["content"][-1]["cache_control"] = cache_marker


def apply_anthropic_cache_control(
    api_messages: List[Dict[str, Any]],
    cache_ttl: str = "5m",
) -> List[Dict[str, Any]]:
    """Apply system_and_3 caching strategy to messages for Anthropic models.

    Places up to 4 cache_control breakpoints: system prompt + last 3 non-system messages.

    Returns:
        New list with shallow copies of only the messages receiving cache_control.
    """
    if not api_messages:
        return api_messages

    # Shallow copy the list
    messages = list(api_messages)

    marker = {"type": "ephemeral"}
    if cache_ttl == "1h":
        marker["ttl"] = "1h"

    # Identify which indices need breakpoints
    target_indices = []
    if messages[0].get("role") == "system":
        target_indices.append(0)

    remaining = 4 - len(target_indices)
    non_sys = [i for i in range(len(messages)) if messages[i].get("role") != "system"]
    target_indices.extend(non_sys[-remaining:])

    # Selective shallow copy only the messages that will be modified
    for idx in target_indices:
        messages[idx] = messages[idx].copy()
        _apply_cache_marker(messages[idx], marker)

    return messages
