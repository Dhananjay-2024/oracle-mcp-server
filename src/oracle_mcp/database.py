# Copyright (c) 2025
# SPDX-License-Identifier: MIT

"""Database connection and operations for Oracle MCP Server."""

import logging
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator, Optional

import oracledb

from oracle_mcp.config import Configuration

logger = logging.getLogger(__name__)


class OracleDatabase:
    """Oracle Database connection and operations manager."""

    def __init__(self, config: Configuration):
        """
        Initialize Oracle Database connection manager.

        Args:
            config: Configuration instance
        """
        self.config = config
        self.pool: Optional[oracledb.ConnectionPool] = None

        # Initialize thick mode if configured
        if config.database.thick_mode:
            try:
                oracledb.init_oracle_client(lib_dir=config.database.thick_lib_dir)
                logger.info("Oracle thick mode initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize thick mode: {e}")

    async def initialize(self) -> None:
        """Initialize connection pool."""
        try:
            conn_params = self.config.get_connection_params()

            self.pool = oracledb.create_pool(
                **conn_params,
                min=self.config.database.pool_min,
                max=self.config.database.pool_max,
                increment=self.config.database.pool_increment,
            )
            logger.info("Connection pool created successfully")
        except Exception as e:
            logger.error(f"Failed to create connection pool: {e}")
            raise

    async def close(self) -> None:
        """Close connection pool."""
        if self.pool:
            self.pool.close()
            logger.info("Connection pool closed")

    @asynccontextmanager
    async def get_connection(self) -> AsyncIterator[oracledb.Connection]:
        """
        Get a connection from the pool.

        Yields:
            Database connection
        """
        if not self.pool:
            await self.initialize()

        connection = self.pool.acquire()
        try:
            yield connection
        finally:
            self.pool.release(connection)

    async def execute_query(
        self, query: str, max_rows: Optional[int] = None
    ) -> dict[str, Any]:
        """
        Execute a SQL query and return results.

        Args:
            query: SQL query to execute
            max_rows: Maximum number of rows to return

        Returns:
            Dictionary containing columns and rows
        """
        # Validate query in read-only mode
        if self.config.database.read_only:
            self._validate_read_only_query(query)

        max_rows = max_rows or self.config.database.max_rows

        async with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                # Set query timeout
                cursor.execute(
                    f"BEGIN DBMS_SESSION.SET_SQL_TRACE(sql_trace => FALSE); END;"
                )

                # Execute query
                cursor.execute(query)

                # Fetch results
                if cursor.description:
                    # SELECT query
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchmany(max_rows)

                    return {
                        "columns": columns,
                        "rows": [list(row) for row in rows],
                        "row_count": len(rows),
                        "truncated": len(rows) == max_rows,
                    }
                else:
                    # DML query
                    conn.commit()
                    return {
                        "message": "Query executed successfully",
                        "rows_affected": cursor.rowcount,
                    }
            finally:
                cursor.close()

    async def describe_table(
        self, table_name: str, schema_name: Optional[str] = None
    ) -> dict[str, Any]:
        """
        Get detailed information about a table.

        Args:
            table_name: Name of the table
            schema_name: Schema name (optional)

        Returns:
            Dictionary containing table information
        """
        table_name = table_name.upper()
        schema_name = schema_name.upper() if schema_name else None

        async with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                # Get column information
                if schema_name:
                    cursor.execute(
                        """
                        SELECT column_name, data_type, data_length, 
                               data_precision, data_scale, nullable
                        FROM all_tab_columns
                        WHERE table_name = :table_name
                          AND owner = :schema_name
                        ORDER BY column_id
                        """,
                        {"table_name": table_name, "schema_name": schema_name},
                    )
                else:
                    cursor.execute(
                        """
                        SELECT column_name, data_type, data_length, 
                               data_precision, data_scale, nullable
                        FROM user_tab_columns
                        WHERE table_name = :table_name
                        ORDER BY column_id
                        """,
                        {"table_name": table_name},
                    )

                columns = []
                for row in cursor.fetchall():
                    columns.append(
                        {
                            "name": row[0],
                            "type": row[1],
                            "length": row[2],
                            "precision": row[3],
                            "scale": row[4],
                            "nullable": row[5] == "Y",
                        }
                    )

                result = {
                    "table_name": table_name,
                    "schema_name": schema_name,
                    "columns": columns,
                }

                # Get indexes if configured
                if self.config.tools.describe_table.get("include_indexes", True):
                    result["indexes"] = await self._get_table_indexes(
                        cursor, table_name, schema_name
                    )

                # Get constraints if configured
                if self.config.tools.describe_table.get("include_constraints", True):
                    result["constraints"] = await self._get_table_constraints(
                        cursor, table_name, schema_name
                    )

                return result
            finally:
                cursor.close()

    async def list_tables(
        self, schema_name: Optional[str] = None, pattern: Optional[str] = None
    ) -> list[dict[str, str]]:
        """
        List tables in a schema.

        Args:
            schema_name: Schema name (optional)
            pattern: Table name pattern (optional)

        Returns:
            List of table information
        """
        schema_name = schema_name.upper() if schema_name else None

        async with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                if schema_name:
                    query = """
                        SELECT owner, table_name, tablespace_name
                        FROM all_tables
                        WHERE owner = :schema_name
                    """
                    params = {"schema_name": schema_name}
                else:
                    query = """
                        SELECT user AS owner, table_name, tablespace_name
                        FROM user_tables
                    """
                    params = {}

                if pattern:
                    query += " AND table_name LIKE :pattern"
                    params["pattern"] = pattern

                query += " ORDER BY table_name"

                cursor.execute(query, params)

                tables = []
                for row in cursor.fetchall():
                    tables.append(
                        {
                            "schema": row[0],
                            "table_name": row[1],
                            "tablespace": row[2],
                        }
                    )

                return tables
            finally:
                cursor.close()

    async def list_schemas(self) -> list[str]:
        """
        List all accessible schemas.

        Returns:
            List of schema names
        """
        async with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    """
                    SELECT DISTINCT owner
                    FROM all_tables
                    ORDER BY owner
                    """
                )

                return [row[0] for row in cursor.fetchall()]
            finally:
                cursor.close()

    async def execute_procedure(
        self, procedure_name: str, parameters: Optional[dict[str, Any]] = None
    ) -> dict[str, Any]:
        """
        Execute a stored procedure or function.

        Args:
            procedure_name: Name of the procedure/function
            parameters: Input parameters (optional)

        Returns:
            Execution result
        """
        if self.config.database.read_only:
            raise ValueError("Procedure execution is disabled in read-only mode")

        parameters = parameters or {}

        async with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                # Build parameter list
                param_list = ", ".join([f":{key}" for key in parameters.keys()])
                call_stmt = f"BEGIN {procedure_name}({param_list}); END;"

                cursor.execute(call_stmt, parameters)
                conn.commit()

                return {
                    "message": f"Procedure {procedure_name} executed successfully"
                }
            finally:
                cursor.close()

    async def get_table_stats(
        self, table_name: str, schema_name: Optional[str] = None
    ) -> dict[str, Any]:
        """
        Get statistics for a table.

        Args:
            table_name: Name of the table
            schema_name: Schema name (optional)

        Returns:
            Dictionary containing table statistics
        """
        table_name = table_name.upper()
        schema_name = schema_name.upper() if schema_name else None

        async with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                # Get row count
                if schema_name:
                    cursor.execute(
                        f"SELECT COUNT(*) FROM {schema_name}.{table_name}"
                    )
                else:
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")

                row_count = cursor.fetchone()[0]

                # Get table size
                if schema_name:
                    cursor.execute(
                        """
                        SELECT SUM(bytes)/1024/1024 AS size_mb
                        FROM dba_segments
                        WHERE segment_name = :table_name
                          AND owner = :schema_name
                        """,
                        {"table_name": table_name, "schema_name": schema_name},
                    )
                else:
                    cursor.execute(
                        """
                        SELECT SUM(bytes)/1024/1024 AS size_mb
                        FROM user_segments
                        WHERE segment_name = :table_name
                        """,
                        {"table_name": table_name},
                    )

                result = cursor.fetchone()
                size_mb = result[0] if result and result[0] else 0

                return {
                    "table_name": table_name,
                    "schema_name": schema_name,
                    "row_count": row_count,
                    "size_mb": float(size_mb),
                }
            finally:
                cursor.close()

    async def _get_table_indexes(
        self, cursor, table_name: str, schema_name: Optional[str]
    ) -> list[dict[str, Any]]:
        """Get indexes for a table."""
        if schema_name:
            cursor.execute(
                """
                SELECT index_name, index_type, uniqueness
                FROM all_indexes
                WHERE table_name = :table_name
                  AND owner = :schema_name
                """,
                {"table_name": table_name, "schema_name": schema_name},
            )
        else:
            cursor.execute(
                """
                SELECT index_name, index_type, uniqueness
                FROM user_indexes
                WHERE table_name = :table_name
                """,
                {"table_name": table_name},
            )

        indexes = []
        for row in cursor.fetchall():
            indexes.append(
                {
                    "name": row[0],
                    "type": row[1],
                    "unique": row[2] == "UNIQUE",
                }
            )
        return indexes

    async def _get_table_constraints(
        self, cursor, table_name: str, schema_name: Optional[str]
    ) -> list[dict[str, Any]]:
        """Get constraints for a table."""
        if schema_name:
            cursor.execute(
                """
                SELECT constraint_name, constraint_type
                FROM all_constraints
                WHERE table_name = :table_name
                  AND owner = :schema_name
                """,
                {"table_name": table_name, "schema_name": schema_name},
            )
        else:
            cursor.execute(
                """
                SELECT constraint_name, constraint_type
                FROM user_constraints
                WHERE table_name = :table_name
                """,
                {"table_name": table_name},
            )

        constraints = []
        for row in cursor.fetchall():
            constraint_types = {
                "P": "PRIMARY KEY",
                "U": "UNIQUE",
                "R": "FOREIGN KEY",
                "C": "CHECK",
            }
            constraints.append(
                {
                    "name": row[0],
                    "type": constraint_types.get(row[1], row[1]),
                }
            )
        return constraints

    def _validate_read_only_query(self, query: str) -> None:
        """
        Validate query for read-only mode.

        Args:
            query: SQL query to validate

        Raises:
            ValueError: If query contains disallowed operations
        """
        query_upper = query.upper().strip()

        # Disallowed keywords in read-only mode
        disallowed_keywords = [
            "INSERT",
            "UPDATE",
            "DELETE",
            "DROP",
            "CREATE",
            "ALTER",
            "TRUNCATE",
            "GRANT",
            "REVOKE",
        ]

        for keyword in disallowed_keywords:
            if keyword in query_upper:
                raise ValueError(
                    f"Operation '{keyword}' is not allowed in read-only mode"
                )
