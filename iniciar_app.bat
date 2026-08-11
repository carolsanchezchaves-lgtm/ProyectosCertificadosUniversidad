@echo off
rem iniciar_app.bat — arranca la app de Academia Horizonte con doble clic.
rem Cambia a la carpeta del proyecto (donde está este archivo).
cd /d "%~dp0"

rem Si no existe el entorno virtual, avisamos cómo crearlo y salimos.
if not exist ".venv\Scripts\python.exe" goto sin_venv

echo.
echo Iniciando Academia Horizonte...
echo Abra http://localhost:5000 en su navegador.
echo Para detenerla: cierre esta ventana o presione Ctrl+C.
echo.

rem Ejecuta la Cocina (app.py). La ventana se queda abierta mientras corra.
.venv\Scripts\python.exe app.py

goto fin

:sin_venv
echo No se encontro el entorno virtual .venv
echo Cree el entorno una sola vez con:
echo   python -m venv .venv
echo   .venv\Scripts\pip install -r requirements.txt
pause
exit /b 1

:fin
pause
