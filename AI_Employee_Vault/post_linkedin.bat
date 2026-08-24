@echo off
REM ============================================================
REM Quick LinkedIn Poster
REM 
REM Usage:
REM   post_linkedin.bat "Your post content here"
REM ============================================================

cd /d "%~dp0"

if "%1"=="" (
    echo.
    echo ============================================================
    echo 🔗 LINKEDIN AUTO-POSTER
    echo ============================================================
    echo.
    echo Usage:
    echo   post_linkedin.bat "Your post content"
    echo.
    echo Example:
    echo   post_linkedin.bat "5 tips for AI automation"
    echo.
    echo ============================================================
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo 🔗 POSTING TO LINKEDIN...
echo ============================================================
echo.

uv run python post_linkedin.py %*

echo.
pause
