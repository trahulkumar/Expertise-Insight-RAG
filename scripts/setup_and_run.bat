@echo off
set PYTHONUTF8=1
REM RAG Module - Automated Setup and Run Script
REM This script creates a UV virtual environment and runs document ingestion

echo ========================================
echo RAG Module - Automated Setup
echo ========================================
echo.

REM Navigate to rag root directory
cd /d "%~dp0.."

REM Check if uv is installed
echo [1/5] Checking UV installation...
where uv >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: UV is not installed.
    echo Install UV using: pip install uv
    echo Or visit: https://github.com/astral-sh/uv
    exit /b 1
)
echo ✓ UV is installed
echo.

REM Create virtual environment if it doesn't exist
echo [2/5] Setting up virtual environment...
if not exist ".venv" (
    echo Creating new UV virtual environment...
    uv venv .venv
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: Failed to create virtual environment
        exit /b 1
    )
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment already exists
)
echo.

REM Activate virtual environment
echo [3/5] Activating virtual environment...
call .venv\Scripts\activate.bat
echo ✓ Virtual environment activated
echo.

REM Install dependencies
echo [4/5] Installing dependencies...
echo Using UV for fast dependency installation...
uv pip install -r requirements.txt
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to install dependencies
    exit /b 1
)
echo ✓ Dependencies installed
echo.

REM Run document ingestion
echo [5/5] Running document ingestion...
echo ========================================
python src\ingest_documents.py
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Document ingestion failed
    exit /b 1
)

echo.
echo ====================COMPLETED==========================
echo.
pause
