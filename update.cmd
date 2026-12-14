@echo off
REM skills-kit daily update entry point. ASCII only: cmd parses this file with the
REM console code page, and non-ASCII text in REM lines gets mis-split and executed.
REM Exit code: 0 = nothing to review, 1 = see build\REVIEW.md (needs a human).
setlocal
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1

set "PY=python"
where py >nul 2>nul && set "PY=py -3"

if not exist build mkdir build
echo [%date% %time%] skills-kit update started >build\update.log
%PY% tools\update_skills.py %* >>build\update.log 2>&1
set "RC=%ERRORLEVEL%"
%PY% tools\write_review.py >>build\update.log 2>&1
%PY% tools\sync_repo.py >>build\update.log 2>&1
echo exit code %RC% >>build\update.log
endlocal & exit /b %RC%
