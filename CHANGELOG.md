# Changelog

All notable changes to the Oracle MCP Server project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-01-07

### Added
- Initial implementation of standalone Oracle MCP Server
- Core database operations module with connection pooling
- Configuration management supporting YAML and environment variables
- Six MCP tools for Oracle database operations:
  - `query_database`: Execute SQL queries
  - `describe_table`: Get table structure details
  - `list_tables`: List tables in a schema
  - `list_schemas`: List all accessible schemas
  - `execute_procedure`: Execute stored procedures
  - `get_table_stats`: Get table statistics
- Support for both stdio and SSE server modes
- Read-only mode for secure data access
- Query validation and SQL injection prevention
- Connection pooling with configurable parameters
- Comprehensive test suite for configuration management
- Documentation:
  - README with installation and usage instructions
  - IMPLEMENTATION.md with architecture details
  - Examples directory with usage patterns
  - Configuration templates (.env.example, conf.yaml.example)
- Development tools:
  - setup.sh for quick setup
  - .gitignore for project files
  - pyproject.toml with dependencies
- MIT License

### Features
- Deer Flow-inspired configuration architecture
- Type-safe Python implementation with full type hints
- Async/await support for database operations
- Configurable query timeouts and row limits
- Table metadata discovery with indexes and constraints
- Schema exploration capabilities
- Stored procedure execution
- Table statistics and performance metrics

### Security
- Read-only mode to prevent unauthorized modifications
- Query validation to prevent dangerous operations
- Connection pooling with limits
- Environment-based credential management
- Support for Oracle Wallet (future enhancement)

### Dependencies
- Python 3.12+
- mcp >= 1.11.0
- python-dotenv >= 1.0.1
- oracledb >= 2.0.0
- pydantic >= 2.0.0
- pyyaml >= 6.0

### Development Dependencies
- ruff >= 0.7.0 (formatting and linting)
- pytest >= 7.4.0 (testing)
- pytest-asyncio >= 0.21.0 (async testing)

## [Unreleased]

### Planned Features
- Query result caching
- Explain plan analysis tool
- Performance tuning recommendations
- Database health check tool
- Query history and favorites
- Oracle Wallet integration
- SSL/TLS encryption support
- Query audit logging
- Prometheus metrics
- Connection pool statistics dashboard
- Result streaming for large datasets
- Query plan caching
- Advanced error recovery
- Multi-database configuration support

### Potential Enhancements
- GraphQL interface for queries
- REST API wrapper
- WebSocket support for real-time queries
- Query result export (CSV, JSON, Excel)
- Visual query builder integration
- Database migration tool
- Backup and restore operations
- Role-based access control (RBAC)
- Query performance profiling
- Automatic index recommendations

---

[0.1.0]: https://github.com/yourrepo/oracle-mcp-server/releases/tag/v0.1.0
