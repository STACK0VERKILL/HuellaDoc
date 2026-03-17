@echo off
title Analizador de Huellas de Documentos
cd /d "%~dp0"

:: ¿Ya somos admin?
net session >nul 2>&1
if %errorLevel% == 0 goto :somos_admin

:: No somos admin — relanzar con elevacion manteniendo ventana abierta
echo Solicitando permisos de administrador...
powershell -Command "Start-Process -FilePath 'cmd.exe' -ArgumentList '/k \"%~f0\"' -Verb RunAs"
exit /b

:somos_admin
echo [OK] Ejecutando como Administrador
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0launcher.ps1"
echo.
echo Proceso finalizado.
pause
