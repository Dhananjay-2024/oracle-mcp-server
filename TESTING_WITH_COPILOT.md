# Testing Oracle MCP Server with GitHub Copilot

Yes! You can test this Oracle MCP Server with GitHub Copilot. Here's how:

## Option 1: GitHub Copilot Chat (VS Code/IntelliJ)

GitHub Copilot doesn't directly support MCP servers yet, but you can:

### A. Use it as a Development Tool

```bash
# Navigate to the project
cd oracle-mcp-server

# Open in VS Code
code .

# Use Copilot to:
# - Generate test cases
# - Review code
# - Suggest improvements
# - Write documentation
```

### B. Test via Claude Desktop (Recommended)

Claude Desktop has native MCP support and works alongside GitHub Copilot.

## Option 2: Test with MCP Inspector (Best for Testing)

The MCP team provides an inspector tool:

```bash
# Install MCP Inspector
npm install -g @modelcontextprotocol/inspector

# Run the inspector with your server
npx @modelcontextprotocol/inspector uv run oracle-mcp-server
```

This opens a web UI where you can:
- See all available tools
- Test each tool interactively
- View request/response data
- Debug connection issues

## Option 3: Direct Testing via Command Line

### Quick Test Script

Create a test file:

```python
# test_manual.py
import asyncio
import sys
sys.path.insert(0, 'src')

from oracle_mcp.config import Configuration
from oracle_mcp.database import OracleDatabase

async def test_connection():
    """Test Oracle connection and basic query."""
    try:
        # Load configuration
        config = Configuration.load()
        print(f"✓ Configuration loaded")
        
        # Create database instance
        db = OracleDatabase(config)
        await db.initialize()
        print(f"✓ Connected to Oracle database")
        
        # Test query
        result = await db.execute_query("SELECT 1 FROM DUAL", max_rows=1)
        print(f"✓ Query executed successfully")
        print(f"Result: {result}")
        
        # Cleanup
        await db.close()
        print(f"✓ Connection closed")
        
        print("\n✅ All tests passed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_connection())
```

Run it:
```bash
cd oracle-mcp-server
uv run python test_manual.py
```

## Option 4: Test with Deer Flow

If you have Deer Flow running:

```bash
# Start Deer Flow server
cd /workspaces/deer-flow.worktrees/worktree-2026-01-07T07-18-55
uv run server.py

# In another terminal, test with curl
curl -X POST http://localhost:8000/api/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "List all tables in the HR schema"}
    ],
    "mcp_settings": {
      "servers": {
        "oracle-db": {
          "transport": "stdio",
          "command": "uv",
          "args": ["run", "--directory", "oracle-mcp-server", "oracle-mcp-server"],
          "env": {
            "ORACLE_DB_CONNECTION_STRING": "hr/hr@localhost:1521/XEPDB1"
          },
          "enabled_tools": ["list_tables", "describe_table"],
          "add_to_agents": ["researcher"]
        }
      }
    }
  }'
```

## Option 5: Integration Test with pytest

```bash
cd oracle-mcp-server

# Run existing tests
uv run pytest -v

# Run with specific Oracle connection
ORACLE_DB_CONNECTION_STRING=system/password@localhost:1521/XEPDB1 \
  uv run pytest -v
```

## Recommended Testing Flow

### 1. Unit Tests (No Oracle needed)
```bash
cd oracle-mcp-server
uv run pytest tests/test_config.py -v
```

### 2. MCP Inspector (Interactive)
```bash
npx @modelcontextprotocol/inspector uv run --directory oracle-mcp-server oracle-mcp-server
```

### 3. Claude Desktop (Full Integration)
Add to `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "oracle-test": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/workspaces/deer-flow.worktrees/worktree-2026-01-07T07-18-55/oracle-mcp-server",
        "oracle-mcp-server"
      ],
      "env": {
        "ORACLE_DB_CONNECTION_STRING": "system/password@localhost:1521/XEPDB1"
      }
    }
  }
}
```

Then in Claude Desktop:
- Ask: "What tools do you have available?"
- Try: "List all tables in the database"
- Test: "Describe the EMPLOYEES table"

## GitHub Copilot Future Support

GitHub is working on MCP integration for Copilot. When available, you'll be able to:

1. Add MCP servers to Copilot settings
2. Use them in chat conversations
3. Have Copilot call your Oracle tools

For now, the best approach is:
- **Development**: Use GitHub Copilot in VS Code
- **Testing**: Use MCP Inspector or Claude Desktop
- **Integration**: Use Deer Flow API

## Quick Verification Checklist

- [ ] Configuration loads without errors
- [ ] Database connection succeeds
- [ ] Tools are registered correctly
- [ ] MCP protocol responses are valid
- [ ] Error handling works properly

## Example Test Session with MCP Inspector

1. **Start Inspector**:
   ```bash
   npx @modelcontextprotocol/inspector uv run oracle-mcp-server
   ```

2. **Open browser** to http://localhost:5173

3. **Test each tool**:
   - Click "list_schemas" → Execute
   - Click "list_tables" → Add schema_name → Execute
   - Click "query_database" → Add SQL query → Execute

4. **Check results** in the response panel

## Troubleshooting

### Inspector doesn't start
```bash
# Install Node.js dependencies
npm install -g @modelcontextprotocol/inspector

# Or use npx (auto-installs)
npx @modelcontextprotocol/inspector --help
```

### Connection fails
```bash
# Test Oracle connection first
sqlplus system/password@localhost:1521/XEPDB1

# Check environment variables
cd oracle-mcp-server
source .env
echo $ORACLE_DB_CONNECTION_STRING
```

### Server doesn't start
```bash
# Install dependencies
cd oracle-mcp-server
uv sync

# Test direct import
uv run python -c "from oracle_mcp.server import main; print('OK')"
```

## Summary

**Best Testing Options (in order):**

1. 🥇 **MCP Inspector** - Interactive web UI for testing
2. 🥈 **Claude Desktop** - Full MCP integration
3. 🥉 **Deer Flow API** - REST API testing
4. 📝 **pytest** - Unit/integration tests
5. 💻 **Manual Python** - Direct code testing

**GitHub Copilot**: Currently use it for development, not runtime MCP testing.

---

For the most interactive testing experience right now, use **MCP Inspector**:

```bash
npx @modelcontextprotocol/inspector uv run --directory oracle-mcp-server oracle-mcp-server
```

This gives you a full UI to explore and test all the tools! 🚀
