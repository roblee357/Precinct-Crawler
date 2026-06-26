@echo off
setlocal enabledelayedexpansion

echo ================================================
echo     Aider + GitHub Repo Setup
echo ================================================
echo.

:: Get the name of the current folder
for %%I in (.) do set "FOLDER_NAME=%%~nI"

echo Current folder name: %FOLDER_NAME%
echo.

:: Check if GitHub CLI (gh) is installed
where gh >nul 2>&1
if errorlevel 1 (
    echo ERROR: GitHub CLI (gh) is not installed.
    echo Please install it from: https://cli.github.com/
    echo Then run this script again.
    pause
    exit /b
)

:: Check if user is logged into GitHub CLI
gh auth status >nul 2>&1
if errorlevel 1 (
    echo You are not logged into GitHub CLI.
    echo Please run: gh auth login
    pause
    exit /b
)

:: Create virtual environment
echo Creating virtual environment...
python3.12 -m venv .venv

:: Upgrade pip and install packages
echo Installing Aider and dependencies...
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install aider-chat pywin32

:: Create requirements.txt
echo Creating requirements.txt...
.venv\Scripts\python.exe -m pip freeze > requirements.txt

:: Initialize Git
echo Initializing Git repository...
git init
git add .
git commit -m "Initial commit - Aider setup"

:: Create GitHub repository with the same name as the folder
echo Creating GitHub repository: %FOLDER_NAME%
gh repo create %FOLDER_NAME% --public --source=. --remote=origin --push

echo.
echo ================================================
echo Setup Complete!
echo.
echo Repository created: https://github.com/YOUR_USERNAME/%FOLDER_NAME%
echo.
echo To start Aider in the future:
echo     .venv\Scripts\activate
echo     aider --model openrouter/deepseek/deepseek-chat
echo ================================================
pause