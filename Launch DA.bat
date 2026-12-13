@echo off
setlocal
pushd "%~dp0" || exit /b 1

if not exist ".venv\Scripts\python.exe" (
    echo Run setup.bat before launching Digital Assistant.
    pause
    popd
    exit /b 1
)

".venv\Scripts\python.exe" main.py
if errorlevel 1 (
    echo Digital Assistant exited with an error. Check the message above.
    echo If a Python package is missing, run setup.bat again.
    pause
    popd
    exit /b 1
)
popd
exit /b 0
