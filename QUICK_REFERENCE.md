# Oracle MCP Server - Quick Reference

## 🚀 Quick Start Commands

```bash
# Setup (first time only)
cd oracle-mcp-server
./setup.sh

# Configure
nano .env  # Add your Oracle connection string

# Run server (stdio mode - default)
uv run oracle-mcp-server

# Run server (SSE mode)
uv run oracle-mcp-server --mode sse --port 3000
```

## 🧪 Testing Commands

```bash
# Run all tests
uv run pytest

# Run with verbose output
uv run pytest -v

# Run with coverage
uv run pytest --cov=src/oracle_mcp --cov-report=term-missing

# Run specific test file
uv run pytest tests/test_config.py

# Run specific test
uv run pytest tests/test_config.py::test_database_config_defaults
```

## 🔧 Development Commands

```bash
# Install dependencies
uv sync

# Install with dev dependencies
uv sync --extra dev

# Format code
uv run ruff format .

# Check linting
uv run ruff check .

# Fix linting issues
uv run ruff check --fix .

# Update dependencies
uv lock --upgrade
```

## 📝 Configuration

### Environment Variables (.env)
```bash
# Minimum required
ORACLE_DB_CONNECTION_STRING=user/pass@host:1521/service

# Optional settings
ORACLE_DB_READ_ONLY=false
ORACLE_DB_MAX_ROWS=1000
ORACLE_DB_QUERY_TIMEOUT=30
ORACLE_DB_POOL_MIN=1
ORACLE_DB_POOL_MAX=5
```

### YAML Configuration (conf.yaml)
```yaml
database:
  connection_string: user/pass@host:1521/service
  read_only: false
  max_rows: 1000
  pool:
    min: 1
    max: 5

tools:
  enabled:
    - query_database
    - describe_table
    - list_tables
    - list_schemas
    - execute_procedure
    - get_table_stats

logging:
  level: INFO
```

## 🔌 Integration Examples

### Deer Flow API Request
```bash
curl -X POST http://localhost:8000/api/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "Query employees table"}],
    "mcp_settings": {
      "servers": {
        "oracle-db": {
          "transport": "stdio",
          "command": "uv",
          "args": ["run", "oracle-mcp-server"],
          "env": {
            "ORACLE_DB_CONNECTION_STRING": "hr/hr@localhost:1521/XEPDB1"
          },
          "enabled_tools": ["query_database"],
          "add_to_agents": ["researcher"]
        }
      }
    }
  }'
```

### Claude Desktop Config
```json
{
  "mcpServers": {
    "oracle": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/oracle-mcp-server", "oracle-mcp-server"],
      "env": {
        "ORACLE_DB_CONNECTION_STRING": "user/pass@host:1521/service"
      }
    }
  }
}
```

## 🛠️ Tool Usage Examples

### query_database
```json
{
  "tool": "query_database",
  "arguments": {
    "query": "SELECT * FROM employees WHERE department_id = 10",
    "max_rows": 100
  }
}
```

### describe_table
```json
{
  "tool": "describe_table",
  "arguments": {
    "table_name": "EMPLOYEES",
    "schema_name": "HR"
  }
}
```

### list_tables
```json
{
  "tool": "list_tables",
  "arguments": {
    "schema_name": "HR",
    "pattern": "EMP%"
  }
}
```

### list_schemas
```json
{
  "tool": "list_schemas",
  "arguments": {}
}
```

### execute_procedure
```json
{
  "tool": "execute_procedure",
  "arguments": {
    "procedure_name": "update_salary",
    "parameters": {
      "emp_id": 100,
      "new_salary": 50000
    }
  }
}
```

### get_table_stats
```json
{
  "tool": "get_table_stats",
  "arguments": {
    "table_name": "EMPLOYEES",
    "schema_name": "HR"
  }
}
```

## 🐛 Debugging

### Check Connection
```bash
# Test Oracle connection manually
sqlplus user/pass@host:1521/service

# Check Oracle listener
lsnrctl status
```

### Enable Debug Logging
```bash
# In .env
LOG_LEVEL=DEBUG

# Or in conf.yaml
logging:
  level: DEBUG
```

### View Logs
```bash
# Run with verbose output
uv run oracle-mcp-server 2>&1 | tee oracle-mcp.log
```

## 📊 Project Structure Reference

```
oracle-mcp-server/
├── src/oracle_mcp/          # Source code
├── tests/                   # Test suite
├── examples/                # Usage examples
├── .env.example             # Environment template
├── conf.yaml.example        # Config template
├── README.md                # Main docs
├── IMPLEMENTATION.md        # Technical details
├── PROJECT_SUMMARY.md       # Project overview
├── QUICK_REFERENCE.md       # This file
└── setup.sh                 # Setup script
```

## 📦 Dependencies

### Production
- mcp >= 1.11.0
- python-dotenv >= 1.0.1
- oracledb >= 2.0.0
- pydantic >= 2.0.0
- pyyaml >= 6.0

### Development
- ruff >= 0.7.0
- pytest >= 7.4.0
- pytest-asyncio >= 0.21.0

## 🔍 Common Issues

### Issue: Connection Failed
```bash
# Check Oracle listener
lsnrctl status

# Test connection
sqlplus user/pass@host:1521/service

# Verify network access
telnet host 1521
```

### Issue: Module Not Found
```bash
# Reinstall dependencies
uv sync --force

# Check Python path
python -c "import sys; print('\n'.join(sys.path))"
```

### Issue: Permission Denied
```bash
# Grant database privileges
GRANT SELECT ANY TABLE TO your_user;
GRANT SELECT ANY DICTIONARY TO your_user;

# For procedure execution
GRANT EXECUTE ON procedure_name TO your_user;
```

## 📖 Documentation Links

- **README.md**: Installation and basic usage
- **IMPLEMENTATION.md**: Architecture and technical details
- **PROJECT_SUMMARY.md**: Complete project overview
- **examples/README.md**: Usage examples and patterns
- **CHANGELOG.md**: Version history

## 🎯 Performance Tips

1. **Connection Pooling**: Adjust pool size based on workload
   ```yaml
   pool:
     min: 5
     max: 20
   ```

2. **Query Limits**: Set appropriate max_rows
   ```yaml
   max_rows: 500
   ```

3. **Timeouts**: Configure based on query complexity
   ```yaml
   query_timeout: 60
   ```

4. **Read-Only Mode**: Use for analytics workloads
   ```yaml
   read_only: true
   ```

## 🔒 Security Checklist

- [ ] Use environment variables for credentials
- [ ] Enable read-only mode for analytics
- [ ] Set appropriate query timeouts
- [ ] Limit max_rows to prevent memory issues
- [ ] Configure connection pool limits
- [ ] Use Oracle Wallet for credential management
- [ ] Enable SSL/TLS for connections
- [ ] Regular security audits

## 📝 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Can't connect to Oracle | Check listener status and connection string |
| Module import error | Run `uv sync --force` |
| Permission denied | Grant necessary database privileges |
| Tests failing | Check test environment configuration |
| Slow queries | Adjust timeout and enable connection pooling |
| Memory issues | Reduce max_rows setting |

## 💡 Tips & Tricks

### Use Aliases
```bash
# Add to ~/.bashrc or ~/.zshrc
alias oracle-mcp='cd /path/to/oracle-mcp-server && uv run oracle-mcp-server'
alias oracle-test='cd /path/to/oracle-mcp-server && uv run pytest'
```

### Watch Mode for Development
```bash
# Auto-reload on changes (requires watchdog)
uv run watchmedo auto-restart -d src/oracle_mcp -p '*.py' -- python -m oracle_mcp.server
```

### Profile Queries
```bash
# Enable explain plan in conf.yaml
tools:
  query_database:
    explain_plan: true
```

---

**For more details**: See README.md and IMPLEMENTATION.md

**Version**: 0.1.0

**Last Updated**: 2025-01-07
