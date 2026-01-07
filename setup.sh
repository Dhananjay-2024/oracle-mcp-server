#!/bin/bash
# Quick setup script for Oracle MCP Server

set -e

echo "🚀 Oracle MCP Server Setup"
echo "=========================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python $python_version detected"
echo ""

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "⚠️  uv is not installed"
    echo "Install uv with: curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi
echo "✓ uv package manager detected"
echo ""

# Install dependencies
echo "Installing dependencies..."
uv sync
echo "✓ Dependencies installed"
echo ""

# Setup configuration files
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "✓ Created .env (please edit with your Oracle credentials)"
else
    echo "✓ .env file already exists"
fi
echo ""

if [ ! -f conf.yaml ]; then
    echo "Creating conf.yaml file..."
    cp conf.yaml.example conf.yaml
    echo "✓ Created conf.yaml"
else
    echo "✓ conf.yaml file already exists"
fi
echo ""

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your Oracle connection details:"
echo "   nano .env"
echo ""
echo "2. Optionally customize conf.yaml:"
echo "   nano conf.yaml"
echo ""
echo "3. Run the server:"
echo "   uv run oracle-mcp-server"
echo ""
echo "4. Or run tests:"
echo "   uv run pytest"
echo ""
