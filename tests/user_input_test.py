# -*- coding: utf-8 -*-
"""The unittests for user input handling."""
from typing import Literal
from unittest.async_case import IsolatedAsyncioTestCase
from unittest.mock import patch, MagicMock

import sys
import types

from pydantic import BaseModel, Field

# Compatibility shim for mcp package versions missing streamablehttp_client.
try:
    import mcp
except ImportError:
    mcp = types.ModuleType("mcp")
    sys.modules["mcp"] = mcp
try:
    import mcp.client as _mcp_client
except ImportError:
    _mcp_client = types.ModuleType("mcp.client")
    sys.modules["mcp.client"] = _mcp_client
    mcp.client = _mcp_client
try:
    import mcp.client.streamable_http as _mcp_streamable_http
except ImportError:
    _mcp_streamable_http = types.ModuleType("mcp.client.streamable_http")
    sys.modules["mcp.client.streamable_http"] = _mcp_streamable_http
    _mcp_client.streamable_http = _mcp_streamable_http
if not hasattr(_mcp_streamable_http, "streamablehttp_client"):
    if hasattr(_mcp_streamable_http, "streamable_http_client"):
        _mcp_streamable_http.streamablehttp_client = _mcp_streamable_http.streamable_http_client
    else:
        _mcp_streamable_http.streamablehttp_client = MagicMock()

from agentscope.agent import UserAgent


class UserInputTest(IsolatedAsyncioTestCase):
    """The user input test class."""

    @patch("builtins.input", side_effect=["Hi!", "sth", "apple"])
    async def test_user_terminal_input(self, mock_input: MagicMock) -> None:
        """Test the user input from terminal."""

        user_agent = UserAgent("Alice")

        class Choice(BaseModel):
            """The choice model."""

            thinking: str = Field(min_length=1, max_length=10)
            """The thinking"""
            decision: Literal["apple", "banana", "cherry"]

        msg_res = await user_agent(structured_model=Choice)

        self.assertEqual(
            msg_res.content,
            "Hi!",
        )

        self.assertEqual(
            msg_res.metadata,
            {
                "thinking": "sth",
                "decision": "apple",
            },
        )

        self.assertEqual(mock_input.call_count, 3)
