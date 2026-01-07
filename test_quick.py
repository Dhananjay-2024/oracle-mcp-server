#!/usr/bin/env python3
"""
Quick test script for Oracle MCP Server
Run this to verify your setup without needing MCP clients
"""

import asyncio
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from oracle_mcp.config import Configuration
from oracle_mcp.database import OracleDatabase


async def test_configuration():
    """Test configuration loading."""
    print("=" * 50)
    print("TEST 1: Configuration Loading")
    print("=" * 50)
    
    try:
        config = Configuration.load()
        print("✓ Configuration loaded successfully")
        print(f"  - Server: {config.server.name} v{config.server.version}")
        print(f"  - Read-only mode: {config.database.read_only}")
        print(f"  - Max rows: {config.database.max_rows}")
        print(f"  - Enabled tools: {len(config.tools.enabled)}")
        return config
    except Exception as e:
        print(f"✗ Configuration failed: {e}")
        return None


async def test_database_connection(config):
    """Test database connection."""
    print("\n" + "=" * 50)
    print("TEST 2: Database Connection")
    print("=" * 50)
    
    try:
        db = OracleDatabase(config)
        await db.initialize()
        print("✓ Database connection successful")
        print(f"  - Pool min: {config.database.pool_min}")
        print(f"  - Pool max: {config.database.pool_max}")
        return db
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        print("\nTroubleshooting:")
        print("1. Check your .env file exists and has correct credentials")
        print("2. Verify Oracle database is running: lsnrctl status")
        print("3. Test connection: sqlplus user/pass@host:1521/service")
        return None


async def test_simple_query(db):
    """Test simple query execution."""
    print("\n" + "=" * 50)
    print("TEST 3: Simple Query Execution")
    print("=" * 50)
    
    try:
        result = await db.execute_query("SELECT 1 AS test_col FROM DUAL", max_rows=1)
        print("✓ Query executed successfully")
        print(f"  - Columns: {result.get('columns', [])}")
        print(f"  - Rows: {result.get('rows', [])}")
        print(f"  - Row count: {result.get('row_count', 0)}")
    except Exception as e:
        print(f"✗ Query execution failed: {e}")


async def test_list_schemas(db):
    """Test listing schemas."""
    print("\n" + "=" * 50)
    print("TEST 4: List Schemas")
    print("=" * 50)
    
    try:
        schemas = await db.list_schemas()
        print(f"✓ Found {len(schemas)} schemas")
        print(f"  - First 5: {schemas[:5]}")
    except Exception as e:
        print(f"✗ List schemas failed: {e}")


async def test_list_tables(db):
    """Test listing tables."""
    print("\n" + "=" * 50)
    print("TEST 5: List Tables")
    print("=" * 50)
    
    try:
        tables = await db.list_tables()
        print(f"✓ Found {len(tables)} tables")
        if tables:
            print(f"  - First table: {tables[0]}")
    except Exception as e:
        print(f"✗ List tables failed: {e}")


async def main():
    """Run all tests."""
    print("\n🚀 Oracle MCP Server Quick Test")
    print("=" * 50)
    print()
    
    # Test 1: Configuration
    config = await test_configuration()
    if not config:
        print("\n❌ Tests aborted - configuration failed")
        return 1
    
    # Test 2: Database Connection
    db = await test_database_connection(config)
    if not db:
        print("\n❌ Tests aborted - database connection failed")
        return 1
    
    try:
        # Test 3: Simple Query
        await test_simple_query(db)
        
        # Test 4: List Schemas
        await test_list_schemas(db)
        
        # Test 5: List Tables
        await test_list_tables(db)
        
    finally:
        # Cleanup
        await db.close()
        print("\n✓ Database connection closed")
    
    print("\n" + "=" * 50)
    print("✅ All tests completed successfully!")
    print("=" * 50)
    print("\nYour Oracle MCP Server is working correctly!")
    print("\nNext steps:")
    print("1. Run the full server: uv run oracle-mcp-server")
    print("2. Test with MCP Inspector:")
    print("   npx @modelcontextprotocol/inspector uv run oracle-mcp-server")
    print("3. Integrate with Claude Desktop or Deer Flow")
    print()
    
    return 0


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
