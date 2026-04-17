@echo off
title Transportes Verona - Servidor de Finanzas
cd /d "%~dp0"

echo ===================================================
echo     INICIANDO SISTEMA DE TRANSPORTES VERONA
echo ===================================================
echo.
echo 1. Abriendo el navegador web...
start http://localhost:8081
echo.
echo 2. Iniciando la base de datos y servidor local...
echo    (Por favor, NO cierres esta ventana negra mientras usas el sistema)
echo.
echo ===================================================
python servidor.py

pause
