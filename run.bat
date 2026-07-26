@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" >nul

powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%CD%\scripts\portable\launch_windows.ps1"
set "SORAWM_EXIT_CODE=%ERRORLEVEL%"

if not "%SORAWM_EXIT_CODE%"=="0" (
    echo.
    echo Sora Watermark Cleaner stopped with error %SORAWM_EXIT_CODE%.
    echo See the message above for the failing portability check.
    pause
)

popd >nul
exit /b %SORAWM_EXIT_CODE%
