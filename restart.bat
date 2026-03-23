@echo off
echo ========================================
echo   Restarting FeatureFlow AI
echo   (Applying Sidebar Fix)
echo ========================================
echo.

echo Stopping any running Streamlit instances...
taskkill /F /IM streamlit.exe 2>nul
timeout /t 2 /nobreak >nul

echo.
echo Clearing Streamlit cache...
streamlit cache clear

echo.
echo Starting FeatureFlow AI with custom sidebar...
echo.
echo IMPORTANT: 
echo - The default navigation is now hidden
echo - You'll see custom sidebar with icons and stats
echo - If you still see old sidebar, press Ctrl+Shift+R
echo.
echo Opening at: http://localhost:8501
echo.

streamlit run app.py

pause
