@echo off
cd /d "%~dp0.."
node "%~dp0play-chapter-one-local.mjs"
if errorlevel 1 pause