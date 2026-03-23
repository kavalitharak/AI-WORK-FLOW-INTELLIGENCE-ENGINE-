@echo off
echo ========================================
echo   FeatureFlow AI - Starting...
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install/update dependencies
echo Installing dependencies...
pip install -r requirements.txt --quiet
echo.

REM Check for .env file
if not exist ".env" (
    echo WARNING: .env file not found!
    echo Please copy .env.example to .env and add your API keys.
    echo.
    pause
)

REM Start Streamlit
echo Starting FeatureFlow AI...
echo Open your browser at: http://localhost:8501
echo.
streamlit run app.py

pause
