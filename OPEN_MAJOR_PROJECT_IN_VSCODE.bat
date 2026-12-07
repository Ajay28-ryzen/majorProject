@echo off
rem Opens the WHOLE major project (all models, obstacle detector, robot design, docs) in VS Code.
set "PROJ=%~dp0MAJOR_PROJECT.code-workspace"
where code >nul 2>&1
if not errorlevel 1 (
  call code "%PROJ%"
  exit /b 0
)
if exist "%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe" (
  start "" "%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe" "%PROJ%"
  exit /b 0
)
if exist "%ProgramFiles%\Microsoft VS Code\Code.exe" (
  start "" "%ProgramFiles%\Microsoft VS Code\Code.exe" "%PROJ%"
  exit /b 0
)
echo VS Code was not found. Open VS Code, choose File - Open Workspace from File, and pick:
echo %PROJ%
pause
