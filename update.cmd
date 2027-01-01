@echo off
setlocal
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
if not exist build mkdir build
echo [%date% %time%] skills-kit update started >build\update.log
%PY% -B tools\write_review.py --run %* >>build\update.log 2>&1
set "RC=%ERRORLEVEL%"
echo exit code %RC% >>build\update.log
endlocal & exit /b %RC%
