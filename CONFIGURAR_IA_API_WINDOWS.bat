@echo off
setlocal
cd /d "%~dp0"
echo API opcional compatible con chat/completions. La IA local funciona sin esto.
echo Ejemplo local de URL: http://localhost:11434/v1/chat/completions
set /p DOCKFLOW_AI_URL=URL completa de la API: 
set /p DOCKFLOW_AI_MODEL=Nombre del modelo disponible en tu proveedor: 
echo La clave es opcional para una API local. No se guardara en archivos.
set /p DOCKFLOW_AI_KEY=Clave de API si corresponde: 
call INICIAR_WINDOWS.bat
