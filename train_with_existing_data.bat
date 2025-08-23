@echo off
echo ========================================
echo TRAINING MODELS WITH EXISTING DATA
echo ========================================
echo.
echo [INFO] Using 23,001 downloaded records:
echo   - 10,687 Crypto records (BTC, ETH, etc.)
echo   - 7,014 Stock records (AAPL, MSFT, etc.)
echo   - 5,300 Sentiment samples
echo.

REM First, combine the downloaded data
echo [1/3] Preparing data...
python -c "import sys; sys.path.insert(0, 'backend'); from src.data.datasets.download_kaggle_working import FinancialDatasetDownloader; d = FinancialDatasetDownloader(); d.create_combined_dataset()"

echo.
echo [2/3] Training models with overfitting prevention...
cd backend
python -m src.training.train_improved_models

echo.
echo [3/3] Training complete!
cd ..

echo.
echo ========================================
echo TRAINING RESULTS SAVED TO:
echo   backend\models\financial\
echo ========================================
pause
