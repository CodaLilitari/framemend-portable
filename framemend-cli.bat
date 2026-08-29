@echo off
REM Added by FrameMend Portable, an independent fork of linkedlist771/SoraWatermarkCleaner.
REM FrameMend Portable command-line launcher.
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" >nul

powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%CD%\scripts\portable\launch_cli_windows.ps1" %*
set "FRAMEMEND_EXIT_CODE=%ERRORLEVEL%"

popd >nul
exit /b %FRAMEMEND_EXIT_CODE%
