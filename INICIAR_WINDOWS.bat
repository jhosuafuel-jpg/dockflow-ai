@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto ready
where py >nul 2>nul
if errorlevel 1 goto plainpython
py -3 -m venv .venv
if errorlevel 1 goto error
goto install
:plainpython
python -m venv .venv
if errorlevel 1 goto error
:install
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto error
:ready
.venv\Scripts\python.exe -c "import django,mcp" >nul 2>nul
if errorlevel 1 goto install
.venv\Scripts\python.exe manage.py migrate --noinput
if errorlevel 1 goto error
.venv\Scripts\python.exe manage.py seed_demo
if errorlevel 1 goto error
.venv\Scripts\python.exe ejecutar.py
if errorlevel 1 goto error
exit /b 0
:error
echo.
echo No se pudo iniciar. Revisa el mensaje anterior.
echo Se necesita Python 3.13 recomendado y conexion para instalar dependencias.
pause
exit /b 1
