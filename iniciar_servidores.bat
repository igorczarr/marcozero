@echo off
title Orion Social Suite - Iniciar Servidores
echo ===================================================
echo   INICIANDO ORION SOCIAL SUITE (BACKEND & FRONTEND)
echo ===================================================
echo.

start "Orion Backend (FastAPI)" cmd /k "python main.py"
start "Orion Frontend (Next.js)" cmd /k "cd frontend && npm run dev"

echo.
echo Servidores iniciados em janelas separadas!
echo Backend:  http://127.0.0.1:8000
echo Frontend: http://localhost:3000
echo ===================================================
