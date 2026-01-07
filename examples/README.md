# Oracle MCP Server - Examples

This directory contains example configurations and usage patterns for the Oracle MCP Server.

## Basic Usage Examples

### 1. Simple Query Execution

```json
{
  "tool": "query_database",
  "arguments": {
    "query": "SELECT * FROM employees WHERE department_id = 10"
  }
}
```

### 2. Describe Table Structure

```json
{
  "tool": "describe_table",
  "arguments": {
    "table_name": "EMPLOYEES",
    "schema_name": "HR"
  }
}
```

### 3. List Tables with Pattern

```json
{
  "tool": "list_tables",
  "arguments": {
    "schema_name": "HR",
    "pattern": "EMP%"
  }
}
```

### 4. Get Table Statistics

```json
{
  "tool": "get_table_stats",
  "arguments": {
    "table_name": "EMPLOYEES",
    "schema_name": "HR"
  }
}
```

## Integration Examples

### Deer Flow Integration

Add to your chat request:

```json
{
  "messages": [
    {
      "role": "user",
      "content": "Query the employees table and show me all records"
    }
  ],
  "mcp_settings": {
    "servers": {
      "oracle-db": {
        "transport": "stdio",
        "command": "uv",
        "args": ["run", "oracle-mcp-server"],
        "env": {
          "ORACLE_DB_CONNECTION_STRING": "hr/hr@localhost:1521/XEPDB1"
        },
        "enabled_tools": [
          "query_database",
          "describe_table",
          "list_tables",
          "get_table_stats"
        ],
        "add_to_agents": ["researcher", "coder"]
      }
    }
  }
}
```

### Claude Desktop Configuration

`claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "oracle-hr": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/path/to/oracle-mcp-server",
        "oracle-mcp-server"
      ],
      "env": {
        "ORACLE_DB_CONNECTION_STRING": "hr/hr@localhost:1521/XEPDB1",
        "ORACLE_DB_READ_ONLY": "true",
        "ORACLE_DB_MAX_ROWS": "100"
      }
    }
  }
}
```

## Configuration Examples

### Development Configuration

`conf.yaml`:

```yaml
database:
  connection_string: dev/dev@localhost:1521/XEPDB1
  read_only: false
  max_rows: 1000
  pool:
    min: 2
    max: 10

tools:
  enabled:
    - query_database
    - describe_table
    - list_tables
    - list_schemas
    - get_table_stats

logging:
  level: DEBUG
```

### Production Configuration (Read-Only)

`conf.yaml`:

```yaml
database:
  connection_string: prod_ro/password@prod-db:1521/PRODDB
  read_only: true
  max_rows: 500
  query_timeout: 15
  pool:
    min: 5
    max: 20
    increment: 2

tools:
  enabled:
    - query_database
    - describe_table
    - list_tables
    - get_table_stats

logging:
  level: INFO
```

### Multi-Schema Configuration

`conf.yaml`:

```yaml
database:
  user: analyst
  password: password
  host: db-server
  port: 1521
  service_name: ANALYTICS
  read_only: true
  max_rows: 10000

tools:
  enabled:
    - query_database
    - describe_table
    - list_tables
    - list_schemas
    - get_table_stats

  list_tables:
    include_system_tables: false

  describe_table:
    include_indexes: true
    include_constraints: true
```

## Advanced Query Examples

### Complex Join Query

```sql
SELECT 
  e.employee_id,
  e.first_name || ' ' || e.last_name AS full_name,
  d.department_name,
  j.job_title,
  e.salary
FROM employees e
JOIN departments d ON e.department_id = d.department_id
JOIN jobs j ON e.job_id = j.job_id
WHERE e.salary > 10000
ORDER BY e.salary DESC
```

### Aggregate Query

```sql
SELECT 
  d.department_name,
  COUNT(*) AS employee_count,
  AVG(e.salary) AS avg_salary,
  MAX(e.salary) AS max_salary
FROM employees e
JOIN departments d ON e.department_id = d.department_id
GROUP BY d.department_name
HAVING COUNT(*) > 5
ORDER BY avg_salary DESC
```

### Date-Based Query

```sql
SELECT 
  employee_id,
  first_name,
  last_name,
  hire_date,
  MONTHS_BETWEEN(SYSDATE, hire_date) / 12 AS years_employed
FROM employees
WHERE hire_date >= ADD_MONTHS(SYSDATE, -60)
ORDER BY hire_date DESC
```

## Error Handling Examples

### Handle Read-Only Mode

When `read_only: true`, DML operations will fail:

```json
{
  "tool": "query_database",
  "arguments": {
    "query": "UPDATE employees SET salary = 50000 WHERE employee_id = 100"
  }
}
```

Response:
```json
{
  "error": "Operation 'UPDATE' is not allowed in read-only mode"
}
```

### Handle Invalid Table

```json
{
  "tool": "describe_table",
  "arguments": {
    "table_name": "NONEXISTENT_TABLE"
  }
}
```

Response:
```json
{
  "columns": []
}
```

## Best Practices

1. **Use Read-Only Mode for Analytics**: Set `read_only: true` for data analysis workloads
2. **Limit Result Sets**: Always set appropriate `max_rows` to prevent memory issues
3. **Use Connection Pooling**: Configure pool sizes based on workload
4. **Schema Qualification**: Always specify schema names in production environments
5. **Query Optimization**: Use EXPLAIN PLAN for complex queries
6. **Security**: Never hardcode credentials; use environment variables or Oracle Wallet
