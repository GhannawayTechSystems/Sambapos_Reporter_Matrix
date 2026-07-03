@echo off
setlocal EnableDelayedExpansion

REM Folder to Watch
set "WATCH=C:\Users\USER\Documents\SambaPOS5\Database Backups"

REM Batch to execute
set "SCRIPT=C:\Users\USER\Documents\gts_reporting\Run_Ghannaway_Reports.bat"

REM Log file
set "LOG=%~dp0ProcessedFiles.log"

if not exist "%LOG%" (
    type nul > "%LOG%"
)

echo =====================================
echo Watching Folder:
echo %WATCH%
echo =====================================

:LOOP

for %%F in ("%WATCH%\*.zip") do (

    REM Check if already processed
    findstr /i /c:"%%~nxF|" "%LOG%" >nul

    if errorlevel 1 (

        echo.
        echo [%DATE% %TIME%]
        echo New ZIP Found: %%~nxF

        REM Wait for the copy to finish
        timeout /t 3 /nobreak >nul

        REM Run the report
        call "%SCRIPT%"

        REM Log the file
        echo %%~nxF^|%DATE% %TIME%>>"%LOG%"

        echo Logged Successfully.

    )

)

timeout /t 2 /nobreak >nul
goto LOOP