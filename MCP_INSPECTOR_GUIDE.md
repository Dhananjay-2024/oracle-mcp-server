# How to Test Oracle MCP Server with MCP Inspector

## 🎯 What is MCP Inspector?

MCP Inspector is an interactive web-based testing tool for MCP servers. It provides:
- Visual interface to see all available tools
- Interactive forms to test each tool
- Real-time request/response viewing
- Easy debugging of MCP protocol

## 📋 Prerequisites

Before starting, make sure you have:
- ✅ Node.js installed (v18 or higher)
- ✅ Oracle MCP Server installed (`uv sync` completed)
- ✅ `.env` file configured with Oracle credentials

## 🚀 Method 1: Start MCP Inspector (Recommended)

### Step 1: Open a Terminal

```bash
cd /workspaces/deer-flow.worktrees/worktree-2026-01-07T07-18-55/oracle-mcp-server
```

### Step 2: Start the Inspector

```bash
npx @modelcontextprotocol/inspector uv run oracle-mcp-server
```

You should see:
```
Starting MCP inspector...
✓ Proxy Server running on http://localhost:6277
✓ MCP Server process started
✓ Inspector UI available at http://localhost:5173
```

### Step 3: Open Your Browser

Navigate to: **http://localhost:5173**

If port 5173 is taken, the inspector will use the next available port (check terminal output).

### Step 4: Explore the Interface

The Inspector UI shows:

**Left Panel - Server Info:**
- Server name: `oracle-mcp-server`
- Server version: `0.1.0`
- Connection status
- Available tools list

**Main Panel - Tools:**
You'll see all 6 Oracle MCP tools:
1. query_database
2. describe_table
3. list_tables
4. list_schemas
5. execute_procedure
6. get_table_stats

### Step 5: Test a Tool

Let's test `list_schemas`:

1. **Click on "list_schemas"** in the tools list
2. **Click "Execute"** (no parameters needed)
3. **View Results** in the response panel

You should see:
```json
{
  "content": [
    {
      "type": "text",
      "text": "[\"HR\", \"SYSTEM\", \"SYS\", ...]"
    }
  ]
}
```

### Step 6: Test with Parameters

Let's test `describe_table`:

1. **Click on "describe_table"**
2. **Fill in parameters:**
   - `table_name`: EMPLOYEES
   - `schema_name`: HR
3. **Click "Execute"**
4. **View Results** - should show columns, types, indexes, constraints

### Step 7: Test SQL Query

Let's test `query_database`:

1. **Click on "query_database"**
2. **Fill in parameters:**
   - `query`: `SELECT * FROM dual`
   - `max_rows`: 1
3. **Click "Execute"**
4. **View Results** - should show query results

## 🔧 Troubleshooting

### Issue 1: Port Already in Use

```bash
# Error: Port 6277 is in use
# Solution: Kill the process or use a different port
lsof -ti:6277 | xargs kill -9
```

Or specify a custom port:
```bash
npx @modelcontextprotocol/inspector --port 7000 uv run oracle-mcp-server
```

### Issue 2: Inspector Won't Start

```bash
# Clear npm cache
npm cache clean --force

# Reinstall inspector
npm install -g @modelcontextprotocol/inspector

# Try again
npx @modelcontextprotocol/inspector uv run oracle-mcp-server
```

### Issue 3: Server Connection Failed

Check if the server runs standalone:
```bash
cd oracle-mcp-server
uv run oracle-mcp-server
```

Should show:
```
INFO - Starting Oracle MCP Server in stdio mode
INFO - Connection pool created successfully
```

Press `Ctrl+C` to stop, then try Inspector again.

### Issue 4: Database Connection Errors

If you see "cannot connect to database":
1. Check your `.env` file has correct credentials
2. Verify Oracle database is running
3. Test connection manually:
   ```bash
   sqlplus user/pass@host:1521/service
   ```

## 🎯 Method 2: Manual Testing (Alternative)

If Inspector has issues, test directly:

### Create Test Script

```bash
cd oracle-mcp-server
cat > test_manual_interaction.py << 'PYTHON_EOF'
import asyncio
import json
from oracle_mcp.server import OracleMCPServer
from oracle_mcp.config import Configuration

async def test_tools():
    config = Configuration.load()
    server = OracleMCPServer(config)
    
    # Test 1: List available tools
    print("\n📋 Available Tools:")
    tools = server.tools_handler.get_tools()
    for i, tool in enumerate(tools, 1):
        print(f"{i}. {tool.name}: {tool.description[:60]}...")
    
    # Test 2: Call list_schemas (no database needed)
    print("\n🧪 Testing list_schemas tool:")
    try:
        result = await server.tools_handler.handle_tool_call(
            "list_schemas", 
            {}
        )
        print(f"Result: {json.dumps(result, indent=2, default=str)[:200]}...")
    except Exception as e:
        print(f"Error (expected if no DB): {e}")
    
    print("\n✅ Manual testing complete!")

asyncio.run(test_tools())
PYTHON_EOF

uv run python test_manual_interaction.py
```

## 📊 Method 3: Using MCP Client Library

Create a Python MCP client:

```python
# test_mcp_client.py
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_with_client():
    server_params = StdioServerParameters(
        command="uv",
        args=["run", "oracle-mcp-server"],
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # List tools
            tools = await session.list_tools()
            print(f"\n📋 Found {len(tools.tools)} tools:")
            for tool in tools.tools:
                print(f"  - {tool.name}")
            
            # Call a tool
            print("\n🧪 Calling list_schemas...")
            result = await session.call_tool("list_schemas", {})
            print(f"Result: {result}")

asyncio.run(test_with_client())
```

Run it:
```bash
uv run python test_mcp_client.py
```

## 🎨 What to Test in Inspector

### Basic Tests
- [ ] **list_schemas** - No parameters needed
- [ ] **list_tables** - Optional: schema_name, pattern
- [ ] **describe_table** - Required: table_name

### SQL Query Tests
- [ ] **query_database** - Simple: `SELECT 1 FROM DUAL`
- [ ] **query_database** - With limit: Add max_rows parameter
- [ ] **query_database** - Complex: JOIN queries

### Statistics Tests
- [ ] **get_table_stats** - Check row counts and sizes

### Advanced Tests
- [ ] **execute_procedure** - If you have stored procedures

## 📸 Expected Inspector Interface

```
┌─────────────────────────────────────────────────────────┐
│  MCP Inspector                                          │
├─────────────┬───────────────────────────────────────────┤
│             │                                           │
│  SERVER     │  TOOLS                                    │
│  INFO       │                                           │
│             │  ▼ query_database                         │
│  Name:      │    Execute SQL queries                    │
│  oracle-    │    [Query input field]                    │
│  mcp-server │    [Max rows input]                       │
│             │    [Execute Button]                       │
│  Status:    │                                           │
│  Connected  │  ▼ describe_table                         │
│             │    Get table structure                    │
│  Tools: 6   │    [Table name input]                     │
│             │    [Schema name input]                    │
│             │    [Execute Button]                       │
│             │                                           │
│             │  ▼ list_tables                            │
│             │  ▼ list_schemas                           │
│             │  ▼ execute_procedure                      │
│             │  ▼ get_table_stats                        │
│             │                                           │
├─────────────┴───────────────────────────────────────────┤
│  RESPONSE                                               │
│                                                         │
│  {                                                      │
│    "content": [                                         │
│      {                                                  │
│        "type": "text",                                  │
│        "text": "[result data here]"                     │
│      }                                                  │
│    ]                                                    │
│  }                                                      │
└─────────────────────────────────────────────────────────┘
```

## 💡 Pro Tips

1. **Start with simple tools** like `list_schemas` (no database needed)
2. **Test incrementally** - verify each tool works before moving to complex queries
3. **Use the Network tab** in Inspector to see raw MCP protocol messages
4. **Keep terminal open** to see server logs
5. **Test error cases** - try invalid table names to see error handling

## 🎯 Quick Start Commands

```bash
# 1. Navigate to project
cd /workspaces/deer-flow.worktrees/worktree-2026-01-07T07-18-55/oracle-mcp-server

# 2. Start Inspector
npx @modelcontextprotocol/inspector uv run oracle-mcp-server

# 3. Open browser
# Go to: http://localhost:5173

# 4. Test a tool
# Click "list_schemas" → Execute
```

## 🆘 Getting Help

If Inspector doesn't work:
1. Check terminal for error messages
2. Verify Oracle MCP server runs standalone: `uv run oracle-mcp-server`
3. Try manual testing methods above
4. Check ports: `lsof -i :5173` and `lsof -i :6277`

## 🎉 Success Indicators

You'll know it's working when:
- ✅ Inspector UI loads in browser
- ✅ Server status shows "Connected"
- ✅ All 6 tools are listed
- ✅ Clicking Execute returns results
- ✅ No errors in terminal

---

**Happy Testing!** 🚀

For more help, see:
- `README.md` - Main documentation
- `TEST_RESULTS.md` - Test results
- `TESTING_WITH_COPILOT.md` - Alternative testing methods
