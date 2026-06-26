@echo off
echo ================================================
echo     Aider Setup Script (Python 3.12)
echo ================================================
echo.

:: Check if Python 3.12 is available
python3.12 --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python 3.12 was not found.
    echo Please install Python 3.12 and make sure "python3.12" works in Command Prompt.
    pause
    exit /b
)

echo Creating virtual environment...
python3.12 -m venv .venv

echo Upgrading pip...
.venv\Scripts\python.exe -m pip install --upgrade pip

echo Installing Aider and required packages...
.venv\Scripts\python.exe -m pip install aider-chat pywin32

echo Creating requirements.txt...
.venv\Scripts\python.exe -m pip freeze > requirements.txt

echo.
echo ================================================
echo Setup Complete!
echo.
echo To start Aider in the future, run:
echo     .venv\Scripts\activate
echo     aider --model openrouter/deepseek/deepseek-chat
echo.
echo Don't forget to set your OpenRouter key:
echo     set OPENROUTER_API_KEY=sk-or-XXXXXXXXXXXXXXXX
echo ================================================
pause