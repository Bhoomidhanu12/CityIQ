@echo off
REM Run CityIQ MCP Server + Agent locally on Windows
echo 🌆 CityIQ - Local Development Mode
echo ====================================

REM Kill previous processes on ports 8000, 8080
taskkill /F /IM python.exe >nul 2>&1
netstat -ano | findstr :8000 | for /f "tokens=5" %%a in ('more') do taskkill /PID %%a /F >nul 2>&1
netstat -ano | findstr :8080 | for /f "tokens=5" %%a in ('more') do taskkill /PID %%a /F >nul 2>&1

REM Install dependencies for Python 3.11 (default 'python')
REM Create venv if not exists
if not exist venv (
  echo 📦 Creating virtual environment...
  python -m venv venv
)
echo 📦 Installing MCP dependencies in venv...
venv\Scripts\pip install -r requirements-mcp.txt -r requirements.txt -q

REM Install main dependencies
echo 📦 Installing main dependencies in venv...
venv\Scripts\pip install -r requirements.txt -q

REM Load .env if exists (for Windows, using python-dotenv via agent)
if exist .env (
  echo 🔑 .env file detected - API key loaded for agent
) else (
  echo ⚠️  No .env file. Create with GOOGLE_API_KEY=your_key for full agent functionality.
)

echo.
echo 🔧 Starting MCP Server on http://localhost:8000 ...
start "MCP Server" venv\Scripts\python mcp_server\server.py

timeout /t 3 >nul
echo ✅ MCP Server started

echo.
echo 🤖 Starting ADK Agent on http://localhost:8080 ...
set MCP_SERVER_URL=http://localhost:8000/sse
start "ADK Agent" venv\Scripts\python main.py

echo.
echo =====================================
echo ✨ CityIQ is running!
echo Frontend: http://localhost:8080
echo MCP Server: http://localhost:8000
echo API Docs: http://localhost:8080/docs
echo.
echo Quick test: curl -X POST http://localhost:8080/query -H "Content-Type: application/json" -d "{\"message\": \"Tell me about Tokyo\"}"
echo.
echo Close this window to stop.
pause
