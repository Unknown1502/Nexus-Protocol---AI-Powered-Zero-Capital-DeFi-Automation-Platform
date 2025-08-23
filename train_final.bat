@echo off
echo ========================================
echo TRAINING WITH 7.5+ MILLION RECORDS
echo ========================================
echo.
echo You have successfully downloaded:
echo   - 7,172,317 Bitcoin 1-min records
echo   - 267,309 Bitcoin 15-min records  
echo   - 66,839 Bitcoin hourly records
echo   - Plus Yahoo Finance data!
echo.

echo Training models now...
echo ----------------------------------------
python backend\src\training\train_improved_models.py

echo.
echo ========================================
echo TRAINING COMPLETE!
echo ========================================
pause
