@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0capture_portfolio.ps1"
echo.
echo Termine - vous pouvez fermer cette fenetre.
pause
