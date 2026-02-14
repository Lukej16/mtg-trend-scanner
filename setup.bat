@echo off
echo ============================================
echo   MTG Trend Scanner - Setup
echo ============================================
echo.

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo ============================================
echo   Setup complete!
echo.
echo   To run the app:
echo     streamlit run app.py
echo.
echo   Make sure to add your API keys in config.py first!
echo ============================================
pause
