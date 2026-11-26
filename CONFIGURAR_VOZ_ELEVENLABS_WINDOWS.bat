@echo off
setlocal
cd /d "%~dp0"
if exist .venv\Scripts\python.exe goto venv
where py >nul 2>nul
if errorlevel 1 goto plain
py -3 configurar_voz.py
if errorlevel 1 goto error
goto launch
:plain
python configurar_voz.py
if errorlevel 1 goto error
goto launch
:venv
.venv\Scripts\python.exe configurar_voz.py
if errorlevel 1 goto error
:launch
call INICIAR_WINDOWS.bat
exit /b
:error
echo Revisa el mensaje anterior. La voz del navegador sigue disponible.
pause
exit /b 1
