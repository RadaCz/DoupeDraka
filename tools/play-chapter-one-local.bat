@echo off
cd /d "%~dp0.."
set "PROJECT_NODE=%~dp0..\.local-node\node-v24.24.0-win-x64\node.exe"
if exist "%PROJECT_NODE%" (
  "%PROJECT_NODE%" "%~dp0play-chapter-one-local.mjs"
) else (
  node "%~dp0play-chapter-one-local.mjs"
)
if errorlevel 1 pause
