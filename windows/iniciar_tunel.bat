@echo off
setlocal
start "Bot Egress SSH Tunnel" /min powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0iniciar_tunel.ps1"
endlocal
