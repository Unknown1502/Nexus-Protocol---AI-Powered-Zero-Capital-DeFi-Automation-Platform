@echo off
echo ========================================
echo NEXUS PROTOCOL - FINANCIAL DATA PIPELINE
echo ========================================
echo.

echo [1/4] Installing required packages...
echo ----------------------------------------
cd backend
pip install yfinance pandas numpy scikit-learn torch matplotlib seaborn tqdm requests -q
if errorlevel 1 (
    echo ERROR: Failed to install packages
    pause
    exit /b 1
)
cd ..

echo.
echo [2/4] Downloading financial datasets...
echo ----------------------------------------
python -c "import sys; sys.path.insert(0, 'backend'); from src.data.datasets.download_financial_datasets import main; main()"
if errorlevel 1 (
    echo WARNING: Some datasets may have failed to download
    echo Continuing with available data...
)

echo.
echo [3/4] Training models with overfitting prevention...
echo ----------------------------------------
python -c "import sys; sys.path.insert(0, 'backend'); from src.training.train_financial_models import main; main()"
if errorlevel 1 (
    echo ERROR: Model training failed
    pause
    exit /b 1
)

echo.
echo [4/4] Generating performance report...
echo ----------------------------------------
python -c "import json; from pathlib import Path; report_path = Path('backend/models/financial/training_report.json'); report = json.load(open(report_path, 'r')) if report_path.exists() else {}; print('\n' + '='*60); print('TRAINING RESULTS WITH OVERFITTING PREVENTION'); print('='*60) if report else print('Report not found')"

echo.
echo ========================================
echo PIPELINE COMPLETE!
echo ========================================
echo.
echo Models trained with the following overfitting prevention:
echo   - Dropout layers (0.3-0.5)
echo   - Batch Normalization
echo   - L2 Regularization
echo   - Early Stopping
echo   - Data Augmentation
echo   - K-Fold Cross Validation
echo   - Label Smoothing
echo   - Gradient Clipping
echo   - Learning Rate Scheduling
echo   - Robust Scaling
echo.
echo Check backend/models/financial/ for trained models
echo Check backend/data/datasets/financial/ for downloaded data
echo.
pause
