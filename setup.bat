@echo off
setlocal
pushd "%~dp0" || exit /b 1

if exist ".venv\Scripts\python.exe" goto install
echo Creating the Digital Assistant virtual environment...
set "PYTHON_MANAGER_AUTOMATIC_INSTALL=false"
py -3.14 -m venv .venv
if errorlevel 1 (
    echo Could not create the virtual environment. Install Python 3.14 from python.org,
    echo then run setup.bat again.
    goto failed
)

:install
".venv\Scripts\python.exe" -c "import sys; sys.exit(sys.version_info < (3, 12))"
if errorlevel 1 (
    echo The existing .venv needs a working Python 3.12 or newer. Rename that folder
    echo and run setup.bat again with Python 3.14 installed.
    goto failed
)
echo Installing Python packages...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip check
if errorlevel 1 goto failed

echo Installing Playwright Chromium...
".venv\Scripts\python.exe" -m playwright install chromium
if errorlevel 1 goto failed
echo Setup complete. Open "Launch DA.bat" to start Digital Assistant.
popd
exit /b 0

:failed
echo Setup did not finish. Check the message above before running setup.bat again.
pause
popd
exit /b 1
