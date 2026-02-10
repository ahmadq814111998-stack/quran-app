@echo off
echo.
echo ============================================
echo    Starting Quran App Server...
echo ============================================
echo.
echo If you see a security prompt, click "Allow access"
echo.
powershell -ExecutionPolicy Bypass -File "%~dp0server.ps1"
pause
