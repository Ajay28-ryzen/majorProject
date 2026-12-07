@echo off
rem Installs the official "Claude Code" extension (anthropic.claude-code) into VS Code.
rem Needs VS Code 1.94 or newer and an internet connection. Safe to run twice.
setlocal
set "CODE="
where code >nul 2>&1 && set "CODE=code"
if not defined CODE if exist "%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd" set "CODE=%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd"
if not defined CODE if exist "%ProgramFiles%\Microsoft VS Code\bin\code.cmd" set "CODE=%ProgramFiles%\Microsoft VS Code\bin\code.cmd"
if not defined CODE goto nocode
echo Installing the Claude Code extension...
call "%CODE%" --install-extension anthropic.claude-code
if errorlevel 1 goto fail
echo.
echo Done. Now open the project with OPEN_MAJOR_PROJECT_IN_VSCODE.bat,
echo click the orange Spark icon (top right) and sign in with your Claude account.
pause
exit /b 0
:nocode
echo VS Code was not found. Install it from https://code.visualstudio.com first.
pause
exit /b 1
:fail
echo The command-line install did not work. Do it by hand instead:
echo   VS Code - press Ctrl+Shift+X - search "Claude Code" - Install (publisher: Anthropic).
pause
exit /b 1
