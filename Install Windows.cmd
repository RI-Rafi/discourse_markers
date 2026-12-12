@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
    py -3 -B setup_capture.py
) else if exist "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" (
    "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -B setup_capture.py
) else (
    python -B setup_capture.py
)
if errorlevel 1 echo Setup failed. Check that Python 3.9 or newer is installed.
pause
