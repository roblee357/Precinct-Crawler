@echo off
title Start Aider

echo ================================================
echo           Starting Aider (DeepSeek)
echo ================================================
echo.

:: Check if the virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Please run Setup-Aider.bat first.
    pause
    exit /b
)

:: Activate the virtual environment and start Aider
call .venv\Scripts\activate.bat

:: Start Aider with DeepSeek via OpenRouter
aider --model openrouter/deepseek/deepseek-chat

echo.
echo Aider has exited.
pause