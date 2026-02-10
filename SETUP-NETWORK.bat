@echo off
echo.
echo ============================================
echo    Setting up Network Access...
echo ============================================
echo.
echo This will allow others to access your Quran app.
echo.

:: Check for admin rights
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo Requesting Administrator privileges...
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

echo Adding firewall rule...
netsh advfirewall firewall delete rule name="Quran App Server" >nul 2>&1
netsh advfirewall firewall add rule name="Quran App Server" dir=in action=allow protocol=tcp localport=3000

echo.
echo Adding URL reservation...
netsh http delete urlacl url=http://+:3000/ >nul 2>&1
netsh http add urlacl url=http://+:3000/ user=Everyone

echo.
echo ============================================
echo    Setup Complete!
echo ============================================
echo.
echo Now run START-SERVER.bat to start the server.
echo Others can access at: http://YOUR-IP:8080
echo.
pause
