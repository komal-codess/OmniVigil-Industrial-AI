@echo off
title Push OmniVigil to GitHub
echo ====================================================================
echo   Pushing OmniVigil to https://github.com/komal-codess/OmniVigil-Industrial-AI
echo ====================================================================
echo.

cd /d "%~dp0"

echo Running git push...
git push -u origin main

echo.
echo ====================================================================
if %ERRORLEVEL% EQU 0 (
    echo SUCCESS! Your project has been uploaded to your GitHub repository!
) else (
    echo Something went wrong. Check your browser to authorize access.
)
echo ====================================================================
echo.
pause
