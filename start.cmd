@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  python -c "import sys,struct;sys.exit(0 if sys.version_info[:2]==(3,13) and struct.calcsize('P')==8 else 1)" >nul 2>nul
  if errorlevel 1 (
    py -3.13 -m venv .venv || goto failed
  ) else (
    python -m venv .venv || goto failed
  )
)
if exist "..\wheels\flask-3.1.2-py3-none-any.whl" (
  .venv\Scripts\python.exe -m pip install --no-index --find-links "..\wheels" -r requirements-windows.txt || goto failed
) else (
  .venv\Scripts\python.exe -m pip install -r requirements-dev.txt || goto failed
)
echo http://127.0.0.1:5000/
.venv\Scripts\python.exe wsgi.py
if errorlevel 1 goto failed
exit /b
:failed
echo Check Python 3.13 x64 and the messages above.
pause
exit /b 1
