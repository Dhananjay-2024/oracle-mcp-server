# Copyright (c) 2025
# SPDX-License-Identifier: MIT

"""Configuration management for Oracle MCP Server."""

import logging
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

import yaml
from dotenv import load_dotenv

logger = logging.getLogger(__name__)


@dataclass
class DatabaseConfig:
    """Database connection configuration."""

    connection_string: Optional[str] = None
    user: Optional[str] = None
    password: Optional[str] = None
    host: Optional[str] = None
    port: int = 1521
    service_name: Optional[str] = None
    thick_mode: bool = False
    thick_lib_dir: Optional[str] = None
    pool_min: int = 1
    pool_max: int = 5
    pool_increment: int = 1
    query_timeout: int = 30
    max_rows: int = 1000
    read_only: bool = False


@dataclass
class ServerConfig:
    """Server configuration."""

    name: str = "oracle-mcp-server"
    version: str = "0.1.0"


@dataclass
class ToolConfig:
    """Tool configuration."""

    enabled: list[str] = field(
        default_factory=lambda: [
            "query_database",
            "describe_table",
            "list_tables",
            "list_schemas",
            "execute_procedure",
            "get_table_stats",
        ]
    )
    query_database: dict[str, Any] = field(
        default_factory=lambda: {
            "max_execution_time": 30,
            "explain_plan": False,
        }
    )
    describe_table: dict[str, Any] = field(
        default_factory=lambda: {
            "include_indexes": True,
            "include_constraints": True,
        }
    )
    list_tables: dict[str, Any] = field(
        default_factory=lambda: {
            "include_system_tables": False,
        }
    )


@dataclass
class LoggingConfig:
    """Logging configuration."""

    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


@dataclass
class Configuration:
    """Main configuration container."""

    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    server: ServerConfig = field(default_factory=ServerConfig)
    tools: ToolConfig = field(default_factory=ToolConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)

    @classmethod
    def load(cls, config_file: Optional[str] = None) -> "Configuration":
        """
        Load configuration from YAML file and environment variables.

        Args:
            config_file: Path to YAML configuration file

        Returns:
            Configuration instance
        """
        # Load environment variables from .env file
        load_dotenv()

        config_data = {}

        # Load from YAML file if provided
        if config_file and Path(config_file).exists():
            with open(config_file, "r") as f:
                config_data = yaml.safe_load(f) or {}
            logger.info(f"Loaded configuration from {config_file}")
        elif Path("conf.yaml").exists():
            with open("conf.yaml", "r") as f:
                config_data = yaml.safe_load(f) or {}
            logger.info("Loaded configuration from conf.yaml")

        # Create configuration instance
        config = cls()

        # Database configuration
        db_config = config_data.get("database", {})

        # Priority: Environment variables > YAML > defaults
        config.database.connection_string = os.getenv(
            "ORACLE_DB_CONNECTION_STRING", db_config.get("connection_string")
        )
        config.database.user = os.getenv("ORACLE_DB_USER", db_config.get("user"))
        config.database.password = os.getenv(
            "ORACLE_DB_PASSWORD", db_config.get("password")
        )
        config.database.host = os.getenv("ORACLE_DB_HOST", db_config.get("host"))
        config.database.port = int(
            os.getenv("ORACLE_DB_PORT", db_config.get("port", 1521))
        )
        config.database.service_name = os.getenv(
            "ORACLE_DB_SERVICE_NAME", db_config.get("service_name")
        )

        # Thick mode settings
        config.database.thick_mode = (
            os.getenv("ORACLE_DB_THICK_MODE", "false").lower() == "true"
            or db_config.get("thick_mode", False)
        )
        config.database.thick_lib_dir = os.getenv(
            "ORACLE_DB_THICK_LIB_DIR", db_config.get("thick_lib_dir")
        )

        # Pool settings
        pool_config = db_config.get("pool", {})
        config.database.pool_min = int(
            os.getenv("ORACLE_DB_POOL_MIN", pool_config.get("min", 1))
        )
        config.database.pool_max = int(
            os.getenv("ORACLE_DB_POOL_MAX", pool_config.get("max", 5))
        )
        config.database.pool_increment = int(
            os.getenv("ORACLE_DB_POOL_INCREMENT", pool_config.get("increment", 1))
        )

        # Query settings
        config.database.query_timeout = int(
            os.getenv("ORACLE_DB_QUERY_TIMEOUT", db_config.get("query_timeout", 30))
        )
        config.database.max_rows = int(
            os.getenv("ORACLE_DB_MAX_ROWS", db_config.get("max_rows", 1000))
        )

        # Security settings
        config.database.read_only = (
            os.getenv("ORACLE_DB_READ_ONLY", "false").lower() == "true"
            or db_config.get("read_only", False)
        )

        # Server configuration
        server_config = config_data.get("server", {})
        config.server.name = server_config.get("name", "oracle-mcp-server")
        config.server.version = server_config.get("version", "0.1.0")

        # Tools configuration
        tools_config = config_data.get("tools", {})
        if "enabled" in tools_config:
            config.tools.enabled = tools_config["enabled"]
        if "query_database" in tools_config:
            config.tools.query_database.update(tools_config["query_database"])
        if "describe_table" in tools_config:
            config.tools.describe_table.update(tools_config["describe_table"])
        if "list_tables" in tools_config:
            config.tools.list_tables.update(tools_config["list_tables"])

        # Logging configuration
        logging_config = config_data.get("logging", {})
        config.logging.level = os.getenv(
            "LOG_LEVEL", logging_config.get("level", "INFO")
        )
        config.logging.format = logging_config.get(
            "format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

        # Validate configuration
        config._validate()

        return config

    def _validate(self) -> None:
        """Validate configuration."""
        # Check if we have either connection_string or individual connection parameters
        if not self.database.connection_string:
            if not all(
                [
                    self.database.user,
                    self.database.password,
                    self.database.host,
                    self.database.service_name,
                ]
            ):
                raise ValueError(
                    "Either ORACLE_DB_CONNECTION_STRING or all of "
                    "(ORACLE_DB_USER, ORACLE_DB_PASSWORD, ORACLE_DB_HOST, ORACLE_DB_SERVICE_NAME) "
                    "must be provided"
                )

        # Validate pool settings
        if self.database.pool_min > self.database.pool_max:
            raise ValueError("pool_min cannot be greater than pool_max")

        if self.database.pool_increment < 1:
            raise ValueError("pool_increment must be at least 1")

        logger.info("Configuration validated successfully")

    def get_connection_params(self) -> dict[str, Any]:
        """
        Get connection parameters for oracledb.

        Returns:
            Dictionary of connection parameters
        """
        if self.database.connection_string:
            return {
                "dsn": self.database.connection_string,
            }
        else:
            return {
                "user": self.database.user,
                "password": self.database.password,
                "dsn": f"{self.database.host}:{self.database.port}/{self.database.service_name}",
            }
