@echo off
setlocal EnableExtensions

title Ghannaway Reporting Engine v1.0
color 0A

REM ===================================================
REM Ghannaway Reporting Engine
REM ===================================================

cd /d "%~dp0"

if not exist logs (
    mkdir logs
)

set LOGFILE=logs\report.log

echo ============================================ > "%LOGFILE%"
echo Ghannaway Reporting Engine >> "%LOGFILE%"
echo Started: %DATE% %TIME% >> "%LOGFILE%"
echo ============================================ >> "%LOGFILE%"

cls
echo.
echo ============================================
echo      GHANNAWAY REPORTING ENGINE
echo ============================================
echo.
echo Starting Report Engine...
echo.

REM Check Python
python --version >nul 2>&1

if errorlevel 1 (

    color 0C

    echo Python is not installed.
    echo Python is not installed. >> "%LOGFILE%"

    timeout /t 3 /nobreak >nul
    exit /b 1

)

REM Run Report
python report.py >> "%LOGFILE%" 2>&1

if errorlevel 1 (

    color 0C

    echo.
    echo ============================================
    echo REPORT FAILED
    echo Check logs\report.log
    echo ============================================

    echo FAILED: %DATE% %TIME% >> "%LOGFILE%"

    timeout /t 3 /nobreak >nul
    exit /b 1

)

color 0A

echo.
echo ============================================
echo REPORT GENERATED AND SENT SUCCESSFULLY
echo ============================================

echo Finished: %DATE% %TIME% >> "%LOGFILE%"
echo SUCCESS >> "%LOGFILE%"

timeout /t 3 /nobreak >nul

exit /b 0