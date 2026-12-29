# -*- coding: utf-8 -*-
"""Compatibility helpers for the MCP streamable HTTP client."""
from mcp.client import streamable_http


streamablehttp_client = getattr(
    streamable_http,
    "streamablehttp_client",
    getattr(streamable_http, "streamable_http_client", None),
)

if streamablehttp_client is None:
    raise ImportError(
        "The installed 'mcp' package does not provide a streamable HTTP "
        "client. Install a supported version, for example "
        "'mcp>=1.13,<2'.",
    )

__all__ = ["streamablehttp_client"]
