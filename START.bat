@echo off
echo ========================================
echo NEXUS REAL DATA DASHBOARD
echo ========================================
echo.
echo Installing dependencies and starting system...
echo.

echo 1. Installing backend dependencies...
cd backend
pip install fastapi uvicorn aiohttp python-dotenv

echo.
echo 2. Starting REAL DATA API server...
start "Real Data API" cmd /k "python run_api_with_real_data.py"

echo.
echo 3. Waiting for API to start...
timeout /t 5 /nobreak > nul

echo.
echo 4. Installing frontend dependencies...
cd ../frontend
call npm install

echo.
echo 5. Starting frontend...
start "Frontend" cmd /k "npm run dev"

echo.
echo ========================================
echo SYSTEM STARTED WITH REAL DATA
echo ========================================
echo.
echo Backend API: http://localhost:8001
echo Frontend Dashboard: http://localhost:5173
echo.
echo REAL DATA from Binance, Coinbase, CoinGecko
echo NO MOCK DATA
echo.
echo Both servers running in separate windows
echo Close this window when done
echo ========================================

pause
