@echo off
REM Installation script for CPR App with Urdu and Voice Features
REM Run this file to automatically install all dependencies

echo.
echo ========================================
echo CPR App - Installation Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org
    pause
    exit /b 1
)

echo [1/3] Installing Python packages...
echo.

REM Install all required packages
pip install --upgrade pip
pip install streamlit
pip install pandas
pip install speech_recognition
pip install pyaudio
pip install pydub
pip install openpyxl
pip install Pillow

echo.
echo [2/3] Verifying installations...
echo.

REM Verify key packages
python -c "import streamlit; print('✓ Streamlit OK')"
python -c "import pandas; print('✓ Pandas OK')"
python -c "import speech_recognition; print('✓ Speech Recognition OK')"

echo.
echo [3/3] Setup Complete!
echo.
echo ========================================
echo Ready to run the app!
echo ========================================
echo.
echo To start the app, run:
echo   streamlit run final.py
echo.
echo The app will open at: http://localhost:8501
echo.
pause
