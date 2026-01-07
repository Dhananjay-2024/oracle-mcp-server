# Copyright (c) 2025
# SPDX-License-Identifier: MIT

"""Tests for Oracle MCP Server configuration."""

import os
from pathlib import Path

import pytest

from oracle_mcp.config import Configuration, DatabaseConfig


def test_database_config_defaults():
    """Test DatabaseConfig default values."""
    config = DatabaseConfig()

    assert config.connection_string is None
    assert config.user is None
    assert config.password is None
    assert config.host is None
    assert config.port == 1521
    assert config.service_name is None
    assert config.thick_mode is False
    assert config.pool_min == 1
    assert config.pool_max == 5
    assert config.pool_increment == 1
    assert config.query_timeout == 30
    assert config.max_rows == 1000
    assert config.read_only is False


def test_configuration_from_env(monkeypatch, tmp_path):
    """Test loading configuration from environment variables."""
    # Set environment variables
    monkeypatch.setenv("ORACLE_DB_CONNECTION_STRING", "test/test@localhost:1521/testdb")
    monkeypatch.setenv("ORACLE_DB_READ_ONLY", "true")
    monkeypatch.setenv("ORACLE_DB_MAX_ROWS", "500")

    config = Configuration.load()

    assert config.database.connection_string == "test/test@localhost:1521/testdb"
    assert config.database.read_only is True
    assert config.database.max_rows == 500


def test_configuration_validation_connection_string(monkeypatch):
    """Test configuration validation with connection string."""
    monkeypatch.setenv("ORACLE_DB_CONNECTION_STRING", "test/test@localhost:1521/testdb")

    config = Configuration.load()
    # Should not raise an error
    assert config.database.connection_string == "test/test@localhost:1521/testdb"


def test_configuration_validation_individual_params(monkeypatch):
    """Test configuration validation with individual parameters."""
    monkeypatch.setenv("ORACLE_DB_USER", "test")
    monkeypatch.setenv("ORACLE_DB_PASSWORD", "test")
    monkeypatch.setenv("ORACLE_DB_HOST", "localhost")
    monkeypatch.setenv("ORACLE_DB_SERVICE_NAME", "testdb")

    config = Configuration.load()
    # Should not raise an error
    assert config.database.user == "test"
    assert config.database.password == "test"
    assert config.database.host == "localhost"
    assert config.database.service_name == "testdb"


def test_configuration_validation_missing_params():
    """Test configuration validation with missing parameters."""
    with pytest.raises(ValueError, match="Either ORACLE_DB_CONNECTION_STRING or all of"):
        Configuration.load()


def test_configuration_get_connection_params_connection_string(monkeypatch):
    """Test getting connection parameters with connection string."""
    monkeypatch.setenv("ORACLE_DB_CONNECTION_STRING", "test/test@localhost:1521/testdb")

    config = Configuration.load()
    params = config.get_connection_params()

    assert "dsn" in params
    assert params["dsn"] == "test/test@localhost:1521/testdb"


def test_configuration_get_connection_params_individual(monkeypatch):
    """Test getting connection parameters with individual params."""
    monkeypatch.setenv("ORACLE_DB_USER", "test")
    monkeypatch.setenv("ORACLE_DB_PASSWORD", "test")
    monkeypatch.setenv("ORACLE_DB_HOST", "localhost")
    monkeypatch.setenv("ORACLE_DB_SERVICE_NAME", "testdb")

    config = Configuration.load()
    params = config.get_connection_params()

    assert params["user"] == "test"
    assert params["password"] == "test"
    assert params["dsn"] == "localhost:1521/testdb"


def test_configuration_pool_validation(monkeypatch):
    """Test pool configuration validation."""
    monkeypatch.setenv("ORACLE_DB_CONNECTION_STRING", "test/test@localhost:1521/testdb")
    monkeypatch.setenv("ORACLE_DB_POOL_MIN", "10")
    monkeypatch.setenv("ORACLE_DB_POOL_MAX", "5")

    with pytest.raises(ValueError, match="pool_min cannot be greater than pool_max"):
        Configuration.load()


def test_configuration_from_yaml(monkeypatch, tmp_path):
    """Test loading configuration from YAML file."""
    # Create a temporary YAML config file
    config_file = tmp_path / "test_conf.yaml"
    config_content = """
database:
  connection_string: yaml/yaml@localhost:1521/yamldb
  read_only: true
  max_rows: 2000

server:
  name: test-oracle-server
  version: 1.0.0

tools:
  enabled:
    - query_database
    - list_tables

logging:
  level: DEBUG
"""
    config_file.write_text(config_content)

    # Change to temp directory so conf.yaml won't be found
    monkeypatch.chdir(tmp_path)

    config = Configuration.load(str(config_file))

    assert config.database.connection_string == "yaml/yaml@localhost:1521/yamldb"
    assert config.database.read_only is True
    assert config.database.max_rows == 2000
    assert config.server.name == "test-oracle-server"
    assert config.server.version == "1.0.0"
    assert "query_database" in config.tools.enabled
    assert "list_tables" in config.tools.enabled
    assert config.logging.level == "DEBUG"
