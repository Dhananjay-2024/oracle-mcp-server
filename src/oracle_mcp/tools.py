# Copyright (c) 2025
# SPDX-License-Identifier: MIT

"""MCP tools for Oracle Database operations."""

import logging
from typing import Any, Optional

from mcp.types import Tool

from oracle_mcp.database import OracleDatabase

logger = logging.getLogger(__name__)


def get_query_database_tool() -> Tool:
    """Get the query_database tool definition."""
    return Tool(
        name="query_database",
        description=(
            "Execute a SQL query on the Oracle database and return results. "
            "Supports SELECT queries for data retrieval and DML operations "
            "(INSERT, UPDATE, DELETE) if not in read-only mode."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "SQL query to execute",
                },
                "max_rows": {
                    "type": "integer",
                    "description": "Maximum number of rows to return (optional)",
                    "minimum": 1,
                },
            },
            "required": ["query"],
        },
    )


def get_describe_table_tool() -> Tool:
    """Get the describe_table tool definition."""
    return Tool(
        name="describe_table",
        description=(
            "Get detailed information about an Oracle table, including columns, "
            "data types, constraints, and indexes."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {
                    "type": "string",
                    "description": "Name of the table to describe",
                },
                "schema_name": {
                    "type": "string",
                    "description": "Schema name (optional, defaults to current user)",
                },
            },
            "required": ["table_name"],
        },
    )


def get_list_tables_tool() -> Tool:
    """Get the list_tables tool definition."""
    return Tool(
        name="list_tables",
        description=(
            "List all tables in a schema. Returns table names, schemas, "
            "and tablespace information."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "schema_name": {
                    "type": "string",
                    "description": "Schema name (optional, defaults to current user)",
                },
                "pattern": {
                    "type": "string",
                    "description": "Table name pattern using SQL LIKE syntax (optional)",
                },
            },
        },
    )


def get_list_schemas_tool() -> Tool:
    """Get the list_schemas tool definition."""
    return Tool(
        name="list_schemas",
        description="List all schemas accessible to the current database user.",
        inputSchema={
            "type": "object",
            "properties": {},
        },
    )


def get_execute_procedure_tool() -> Tool:
    """Get the execute_procedure tool definition."""
    return Tool(
        name="execute_procedure",
        description=(
            "Execute an Oracle stored procedure or function. "
            "Disabled in read-only mode."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "procedure_name": {
                    "type": "string",
                    "description": "Name of the procedure or function to execute",
                },
                "parameters": {
                    "type": "object",
                    "description": "Input parameters as key-value pairs (optional)",
                },
            },
            "required": ["procedure_name"],
        },
    )


def get_table_stats_tool() -> Tool:
    """Get the get_table_stats tool definition."""
    return Tool(
        name="get_table_stats",
        description=(
            "Get statistics for an Oracle table, including row count, "
            "size in MB, and index information."
        ),
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {
                    "type": "string",
                    "description": "Name of the table",
                },
                "schema_name": {
                    "type": "string",
                    "description": "Schema name (optional, defaults to current user)",
                },
            },
            "required": ["table_name"],
        },
    )


class OracleTools:
    """Oracle Database MCP tools handler."""

    def __init__(self, db: OracleDatabase, enabled_tools: list[str]):
        """
        Initialize Oracle tools handler.

        Args:
            db: Oracle database instance
            enabled_tools: List of enabled tool names
        """
        self.db = db
        self.enabled_tools = enabled_tools

        # Map tool names to definitions
        self._tool_definitions = {
            "query_database": get_query_database_tool(),
            "describe_table": get_describe_table_tool(),
            "list_tables": get_list_tables_tool(),
            "list_schemas": get_list_schemas_tool(),
            "execute_procedure": get_execute_procedure_tool(),
            "get_table_stats": get_table_stats_tool(),
        }

        # Map tool names to handlers
        self._tool_handlers = {
            "query_database": self._handle_query_database,
            "describe_table": self._handle_describe_table,
            "list_tables": self._handle_list_tables,
            "list_schemas": self._handle_list_schemas,
            "execute_procedure": self._handle_execute_procedure,
            "get_table_stats": self._handle_get_table_stats,
        }

    def get_tools(self) -> list[Tool]:
        """
        Get list of enabled tool definitions.

        Returns:
            List of Tool objects
        """
        return [
            self._tool_definitions[name]
            for name in self.enabled_tools
            if name in self._tool_definitions
        ]

    async def handle_tool_call(self, name: str, arguments: dict[str, Any]) -> Any:
        """
        Handle a tool call.

        Args:
            name: Tool name
            arguments: Tool arguments

        Returns:
            Tool execution result

        Raises:
            ValueError: If tool is not enabled or doesn't exist
        """
        if name not in self.enabled_tools:
            raise ValueError(f"Tool '{name}' is not enabled")

        if name not in self._tool_handlers:
            raise ValueError(f"Tool '{name}' not found")

        handler = self._tool_handlers[name]
        try:
            result = await handler(arguments)
            return result
        except Exception as e:
            logger.error(f"Error executing tool '{name}': {e}")
            raise

    async def _handle_query_database(self, arguments: dict[str, Any]) -> dict[str, Any]:
        """Handle query_database tool call."""
        query = arguments.get("query")
        max_rows = arguments.get("max_rows")

        if not query:
            raise ValueError("query parameter is required")

        result = await self.db.execute_query(query, max_rows)
        return result

    async def _handle_describe_table(self, arguments: dict[str, Any]) -> dict[str, Any]:
        """Handle describe_table tool call."""
        table_name = arguments.get("table_name")
        schema_name = arguments.get("schema_name")

        if not table_name:
            raise ValueError("table_name parameter is required")

        result = await self.db.describe_table(table_name, schema_name)
        return result

    async def _handle_list_tables(self, arguments: dict[str, Any]) -> list[dict[str, str]]:
        """Handle list_tables tool call."""
        schema_name = arguments.get("schema_name")
        pattern = arguments.get("pattern")

        result = await self.db.list_tables(schema_name, pattern)
        return result

    async def _handle_list_schemas(self, arguments: dict[str, Any]) -> list[str]:
        """Handle list_schemas tool call."""
        result = await self.db.list_schemas()
        return result

    async def _handle_execute_procedure(self, arguments: dict[str, Any]) -> dict[str, Any]:
        """Handle execute_procedure tool call."""
        procedure_name = arguments.get("procedure_name")
        parameters = arguments.get("parameters", {})

        if not procedure_name:
            raise ValueError("procedure_name parameter is required")

        result = await self.db.execute_procedure(procedure_name, parameters)
        return result

    async def _handle_get_table_stats(self, arguments: dict[str, Any]) -> dict[str, Any]:
        """Handle get_table_stats tool call."""
        table_name = arguments.get("table_name")
        schema_name = arguments.get("schema_name")

        if not table_name:
            raise ValueError("table_name parameter is required")

        result = await self.db.get_table_stats(table_name, schema_name)
        return result
