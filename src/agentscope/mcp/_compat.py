# -*- coding: utf-8 -*-
"""Compatibility helpers for the MCP Python SDK.

The MCP SDK has moved several public symbols between releases.  Resolving
them lazily here keeps AgentScope importable across those releases instead
of depending on hard-coded import paths at module import time.
"""
import importlib
from functools import lru_cache
from typing import Any


@lru_cache(maxsize=None)
def _import_attr(
    module_names: tuple[str, ...],
    attribute_names: tuple[str, ...],
) -> Any:
    """Import the first available attribute from the given modules."""
    errors: list[ImportError] = []
    for module_name in module_names:
        try:
            module = importlib.import_module(module_name)
        except ImportError as e:
            errors.append(e)
            continue

        for attribute_name in attribute_names:
            if hasattr(module, attribute_name):
                return getattr(module, attribute_name)

    raise ImportError(
        f"None of {attribute_names} found in modules {module_names}",
    ) from (errors[0] if errors else None)


def get_client_session() -> Any:
    """Return the MCP client session class."""
    return _import_attr(
        ("mcp.client.session", "mcp"),
        ("ClientSession",),
    )


def get_sse_client() -> Any:
    """Return the MCP SSE client factory."""
    return _import_attr(
        ("mcp.client.sse", "mcp"),
        ("sse_client",),
    )


def get_stdio_client() -> Any:
    """Return the MCP stdio client factory."""
    return _import_attr(
        ("mcp.client.stdio", "mcp"),
        ("stdio_client",),
    )


def get_stdio_server_parameters() -> Any:
    """Return the MCP stdio server parameters class."""
    return _import_attr(
        ("mcp.client.stdio", "mcp"),
        ("StdioServerParameters",),
    )


def get_streamablehttp_client() -> Any:
    """Return the streamable HTTP client factory from the MCP SDK.

    Older SDKs expose ``streamablehttp_client`` while newer releases renamed
    it to ``streamable_http_client``.  The module location has also changed
    across releases, so try the known locations and names.  Resolve this
    lazily to keep one unavailable optional transport from breaking the whole
    AgentScope import graph.
    """
    return _import_attr(
        (
            "mcp.client.streamable_http",
            "mcp.client.streamable_http_client",
            "mcp",
        ),
        ("streamable_http_client", "streamablehttp_client"),
    )
