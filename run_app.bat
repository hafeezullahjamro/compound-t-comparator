@echo off
setlocal

REM === Always run from this folder ===
cd /d "%~dp0"

REM === Single-instance lock (simple) ===
set LOCKFILE=%TEMP%\ctc_app.lock
if exist "%LOCKFILE%" (
  echo App already starting/running. Opening browser...
  start "" http://127.0.0.1:8501
  exit /b
)
echo %DATE% %TIME% > "%LOCKFILE%"

REM === Use your venv ===
call ".venv\Scripts\activate.bat"

REM === Stop Streamlit from opening its own tabs ===
set BROWSER=none

REM === Start Streamlit in background window (don’t reuse this console) ===
start "" /min cmd /c ^
  python -m streamlit run app.py --server.headless true --server.fileWatcherType none --server.address 127.0.0.1 --server.port 8501

REM === Wait until the port is actually open (max ~30s), then open ONE tab ===
for /l %%I in (1,1,60) do (
  powershell -NoProfile -Command ^
    "try{$c=New-Object Net.Sockets.TcpClient('127.0.0.1',8501);$c.Close();exit 0}catch{exit 1}"
  if not errorlevel 1 goto OPEN
  timeout /t 1 >nul
)

:OPEN
start "" http://127.0.0.1:8501

REM === Remove lock after a short delay (server will keep running) ===
timeout /t 2 >nul
del "%LOCKFILE%" 2>nul

endlocal
