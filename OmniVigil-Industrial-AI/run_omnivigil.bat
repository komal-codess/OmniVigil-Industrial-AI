@echo off
title OmniVigil - Industrial AI Guardian
echo ========================================================
echo   OmniVigil: Industrial Edge AI and Machine Guardian
echo ========================================================
echo.

cd /d "%~dp0"

IF EXIST ".venv\Scripts\python.exe" (
    echo Activating project virtual environment...
    ".venv\Scripts\python.exe" start.py
) ELSE (
    echo [ERROR] Virtual environment not found! Please run 'python -m venv .venv' first.
    pause
)
