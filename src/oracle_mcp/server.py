# Copyright (c) 2025
# SPDX-License-Identifier: MIT

"""Oracle MCP Server main entry point."""

import argparse
import asyncio
import json
import logging
import sys
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from oracle_mcp.config import Configuration
from oracle_mcp.database import OracleDatabase
from oracle_mcp.tools import OracleTools

logger = logging.getLogger(__name__)


class OracleMCPServer:
    """Oracle MCP Server."""

    def __init__(self, config: Configuration):
        """
        Initialize Oracle MCP Server.

        Args:
            config: Configuration instance
        """
        self.config = config
        self.db = OracleDatabase(config)
        self.tools_handler = OracleTools(self.db, config.tools.enabled)

        # Create MCP server
        self.server = Server(config.server.name)

        # Register handlers
        self._register_handlers()

    def _register_handlers(self) -> None:
        """Register MCP server handlers."""

        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            """List available tools."""
            return self.tools_handler.get_tools()

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Any) -> list[TextContent]:
            """Handle tool calls."""
            try:
                result = await self.tools_handler.handle_tool_call(name, arguments)

                # Format result as JSON
                result_text = json.dumps(result, indent=2, default=str)

                return [TextContent(type="text", text=result_text)]
            except Exception as e:
                error_msg = f"Error executing tool '{name}': {str(e)}"
                logger.error(error_msg)
                return [TextContent(type="text", text=error_msg)]

    async def run_stdio(self) -> None:
        """Run server in stdio mode."""
        logger.info("Starting Oracle MCP Server in stdio mode")

        # Initialize database
        await self.db.initialize()

        try:
            # Run stdio server
            async with stdio_server() as (read_stream, write_stream):
                await self.server.run(
                    read_stream,
                    write_stream,
                    self.server.create_initialization_options(),
                )
        finally:
            await self.db.close()

    async def run_sse(self, host: str = "0.0.0.0", port: int = 3000) -> None:
        """
        Run server in SSE mode.

        Args:
            host: Host to bind to
            port: Port to bind to
        """
        logger.info(f"Starting Oracle MCP Server in SSE mode on {host}:{port}")

        # Initialize database
        await self.db.initialize()

        try:
            # Import SSE server dependencies
            from mcp.server.sse import SseServerTransport
            from starlette.applications import Starlette
            from starlette.routing import Route
            import uvicorn

            # Create SSE endpoint
            sse = SseServerTransport("/messages")

            async def handle_sse(request):
                async with sse.connect_sse(
                    request.scope, request.receive, request._send
                ) as streams:
                    await self.server.run(
                        streams[0], streams[1], self.server.create_initialization_options()
                    )

            # Create Starlette app
            app = Starlette(
                routes=[
                    Route("/messages", endpoint=handle_sse),
                ]
            )

            # Run server
            config = uvicorn.Config(app, host=host, port=port, log_level="info")
            server = uvicorn.Server(config)
            await server.serve()
        finally:
            await self.db.close()


def setup_logging(config: Configuration) -> None:
    """
    Setup logging configuration.

    Args:
        config: Configuration instance
    """
    logging.basicConfig(
        level=getattr(logging, config.logging.level),
        format=config.logging.format,
    )


def main() -> None:
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Oracle MCP Server")
    parser.add_argument(
        "--config",
        type=str,
        help="Path to configuration file (default: conf.yaml)",
    )
    parser.add_argument(
        "--mode",
        type=str,
        choices=["stdio", "sse"],
        default="stdio",
        help="Server mode (default: stdio)",
    )
    parser.add_argument(
        "--host",
        type=str,
        default="0.0.0.0",
        help="Host to bind to in SSE mode (default: 0.0.0.0)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=3000,
        help="Port to bind to in SSE mode (default: 3000)",
    )

    args = parser.parse_args()

    try:
        # Load configuration
        config = Configuration.load(args.config)

        # Setup logging
        setup_logging(config)

        # Create and run server
        server = OracleMCPServer(config)

        if args.mode == "stdio":
            asyncio.run(server.run_stdio())
        elif args.mode == "sse":
            asyncio.run(server.run_sse(args.host, args.port))

    except KeyboardInterrupt:
        logger.info("Server stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
