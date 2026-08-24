@echo off
REM ============================================================
REM AI Employee - Send All Approved Emails
REM ============================================================
REM This script sends all emails in the Approved folder

cd /d "%~dp0"

echo ============================================================
echo 📧 AI EMPLOYEE - SEND APPROVED EMAILS
echo ============================================================
echo.

REM Check if there are any approved emails
dir /b Approved\*.md > temp.txt
set /p first_email=<temp.txt
del temp.txt

if "%first_email%"=="" (
    echo No approved emails found in Approved\ folder
    echo.
    pause
    exit /b 0
)

echo Found approved email(s). Sending...
echo.

REM Send each approved email
for %%f in (Approved\*.md) do (
    echo Sending: %%f
    uv run python send_approved_email.py "%%f"
    echo.
)

echo ============================================================
echo ✅ All approved emails sent!
echo ============================================================
echo.
pause
