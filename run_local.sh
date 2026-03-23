#!/bin/bash
# =============================================================
# Run EVERYTHING locally for testing in VSCode
# Usage: ./run_local.sh
# =============================================================

echo ""
echo "🌆 CityIQ - Local Development Mode"
echo "===================================="
echo ""

# Kill anything on ports 8000 and 8080
echo "🧹 Cleaning up ports..."
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
lsof -ti:8080 | xargs kill -9 2>/dev/null || true

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q -r requirements.txt
pip install -q -r requirements-mcp.txt

echo ""
echo "🔧 Starting MCP Server on http://localhost:8000 ..."
python mcp_server/server.py &
MCP_PID=$!

# Wait for MCP server to be ready
sleep 3
echo "✅ MCP Server started (PID: $MCP_PID)"

echo ""
echo "🤖 Starting ADK Agent on http://localhost:8080 ..."
export MCP_SERVER_URL="http://localhost:8000/sse"
python main.py &
AGENT_PID=$!

sleep 3
echo "✅ Agent started (PID: $AGENT_PID)"

echo ""
echo "===================================="
echo "✨ CityIQ is running!"
echo "  Frontend: http://localhost:8080"
echo "  API Docs: http://localhost:8080/docs"
echo "  Health:   http://localhost:8080/health"
echo ""
echo "Quick test:"
echo "  curl -X POST http://localhost:8080/query \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"message\": \"Tell me about Tokyo\"}'"
echo ""
echo "Press Ctrl+C to stop everything"
echo "===================================="

# Cleanup on exit
trap "echo ''; echo '🛑 Stopping...'; kill $MCP_PID $AGENT_PID 2>/dev/null; exit" INT TERM

# Wait
wait
