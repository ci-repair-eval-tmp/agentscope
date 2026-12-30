# -*- coding: utf-8 -*-
"""The base class for MCP clients in AgentScope."""
from abc import abstractmethod
from importlib import import_module
from typing import Any, Callable, List

import mcp.types

from .._logging import logger
from ..message import ImageBlock, Base64Source, AudioBlock, TextBlock


_MCP_SERVER_CLASS_CANDIDATES = (
    ("mcp.server.mcpserver", "MCPServer"),
    ("mcp.server.fastmcp", "FastMCP"),
)

_streamable_http = import_module("mcp.client.streamable_http")

streamablehttp_client: Any = getattr(
    _streamable_http,
    "streamablehttp_client",
    getattr(_streamable_http, "streamable_http_client", None),
)
if streamablehttp_client is None:
    raise ImportError(
        "The installed mcp package does not provide a streamable HTTP "
        "client.",
    )


def get_mcp_server_class() -> Any:
    """Get the high-level MCP server class provided by the installed mcp
    package."""
    for module_name, class_name in _MCP_SERVER_CLASS_CANDIDATES:
        try:
            return getattr(import_module(module_name), class_name)
        except (ImportError, AttributeError):
            continue
    raise ImportError(
        "The installed mcp package does not provide a high-level MCP server "
        "class.",
    )


class MCPClientBase:
    """Base class for MCP clients."""

    def __init__(self, name: str) -> None:
        """Initialize the MCP client with a name.

        Args:
            name (`str`):
                The name to identify the MCP server, which should be unique
                across the MCP servers.
        """
        self.name = name

    @abstractmethod
    async def get_callable_function(
        self,
        func_name: str,
        wrap_tool_result: bool = True,
    ) -> Callable:
        """Get a tool function by its name."""

    @staticmethod
    def _convert_mcp_content_to_as_blocks(
        mcp_content_blocks: list,
    ) -> List[TextBlock | ImageBlock | AudioBlock]:
        """Convert MCP content to AgentScope blocks."""

        as_content: list = []
        for content in mcp_content_blocks:
            if isinstance(content, mcp.types.TextContent):
                as_content.append(
                    TextBlock(
                        type="text",
                        text=content.text,
                    ),
                )
            elif isinstance(content, mcp.types.ImageContent):
                as_content.append(
                    ImageBlock(
                        type="image",
                        source=Base64Source(
                            type="base64",
                            media_type=content.mimeType,
                            data=content.data,
                        ),
                    ),
                )
            elif isinstance(content, mcp.types.AudioContent):
                as_content.append(
                    AudioBlock(
                        type="audio",
                        source=Base64Source(
                            type="base64",
                            media_type=content.mimeType,
                            data=content.data,
                        ),
                    ),
                )
            else:
                logger.warning(
                    "Unsupported content type: %s. Skipping this content.",
                    type(content),
                )
        return as_content
