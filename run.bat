@echo off
REM Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" >nul

powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%CD%\scripts\portable\launch_windows.ps1"
set "FRAMEMEND_EXIT_CODE=%ERRORLEVEL%"

REM 75 means a verified update helper now owns the transaction and relaunch.
REM Exit this cmd.exe promptly so the helper can replace run.bat safely.
if "%FRAMEMEND_EXIT_CODE%"=="75" (
    popd >nul
    exit /b 0
)

if not "%FRAMEMEND_EXIT_CODE%"=="0" (
    echo.
    echo FrameMend Portable stopped with error %FRAMEMEND_EXIT_CODE%.
    echo See the message above for the failing portability check.
    pause
)

popd >nul
exit /b %FRAMEMEND_EXIT_CODE%
