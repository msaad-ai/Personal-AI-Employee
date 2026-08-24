@echo off
REM ============================================================
REM AI Employee - Start Email MCP Server
REM ============================================================
REM This script starts the Email MCP Server for automatic email sending
REM 
REM Requirements:
REM   - Node.js installed
REM   - googleapis package installed (npm install googleapis)
REM   - Gmail credentials configured
REM ============================================================

cd /d "%~dp0"

echo ============================================================
echo 📧 AI EMPLOYEE - EMAIL MCP SERVER
echo ============================================================
echo.
echo Starting Email MCP Server...
echo.
echo This server will:
echo   • Listen on http://localhost:3000
echo   • Send emails from Approved/ folder
echo   • Use Gmail API with OAuth2
echo.
echo Press Ctrl+C to stop
echo ============================================================
echo.

REM Check if node_modules exists
if not exist "node_modules\googleapis" (
    echo ⚠️  googleapis package not found!
    echo.
    echo Installing dependencies...
    echo.
    call npm install googleapis
    if errorlevel 1 (
        echo.
        echo ❌ Failed to install dependencies!
        echo Please run: npm install googleapis
        pause
        exit /b 1
    )
    echo.
    echo ✅ Dependencies installed!
    echo.
)

REM Start the server
node email_mcp_server.js

pause
