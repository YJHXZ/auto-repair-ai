@echo off
title Car Repair AI Backend
echo.
echo Car Repair AI System v1.0.0
echo.
echo Killing old processes...
taskkill /F /IM python.exe >nul 2>&1
ping 127.0.0.1 -n 3 >nul 2>&1

echo Starting backend at http://localhost:8000
echo.

python "F:\汽修AI智能问答与工单系统 FDE 落地项目\backend\main.py"

pause