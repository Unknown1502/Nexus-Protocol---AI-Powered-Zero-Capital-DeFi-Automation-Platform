@echo off
echo ========================================
echo NEXUS PROTOCOL - COMPLETE DATA PIPELINE
echo WITH KAGGLE DATASETS
echo ========================================
echo.

echo [1/4] Downloading Kaggle datasets (2.5M+ records)...
echo ----------------------------------------
python -c "from backend.src.data.datasets.download_kaggle_working import FinancialDatasetDownloader; d = FinancialDatasetDownloader(); d.download_all_datasets()"

echo.
echo [2/4] Installing required ML packages...
pip install scikit-learn joblib ta yfinance kaggle --quiet

echo.
echo [3/4] Training models with overfitting prevention...
echo ----------------------------------------
cd backend
python -m src.training.train_improved_models
cd ..

echo.
echo [4/4] Verifying results...
echo ----------------------------------------
python -c "import json; r = json.load(open('backend/models/financial/improved_results.json')); print(f'Best Accuracy: {max(r.get(\"random_forest\", {}).get(\"test_accuracy\", 0), r.get(\"gradient_boosting\", {}).get(\"test_accuracy\", 0), r.get(\"ensemble\", {}).get(\"test_accuracy\", 0)):.2%}')"

echo.
echo ========================================
echo TRAINING COMPLETE!
echo Models saved to: backend\models\financial\
echo ========================================
pause
