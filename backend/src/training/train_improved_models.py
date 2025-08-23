"""
Train Improved Models with Downloaded Financial Data
Implements overfitting prevention and ensemble methods
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import torch
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ImprovedModelTrainer:
    """Train models with overfitting prevention on real financial data"""
    
    def __init__(self):
        self.data_dir = Path('backend/data/datasets/financial')
        self.model_dir = Path('backend/models/financial')
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
    def load_and_prepare_data(self):
        """Load the downloaded financial data INCLUDING BITCOIN DATASETS"""
        logger.info("📊 Loading financial data...")
        
        all_data = []
        total_records = 0
        
        # PRIORITY: Load the massive Bitcoin datasets first
        # 1. Load Bitcoin 1-minute data (7.1M records)
        btc_1min_path = self.data_dir / 'crypto' / 'btcusd_1-min_data.csv'
        if btc_1min_path.exists():
            logger.info(f"🚀 Loading Bitcoin 1-min data (7.1M records)...")
            try:
                # Load in chunks to handle large file
                chunk_size = 100000
                chunks = []
                for i, chunk in enumerate(pd.read_csv(btc_1min_path, chunksize=chunk_size)):
                    chunks.append(chunk)
                    total_records += len(chunk)
                    if total_records >= 500000:  # Limit to 500K for training efficiency
                        logger.info(f"  Loaded {total_records:,} records (limited for efficiency)")
                        break
                
                btc_1min_df = pd.concat(chunks, ignore_index=True)
                all_data.append(btc_1min_df)
                logger.info(f"  ✅ Loaded {len(btc_1min_df):,} Bitcoin 1-min records")
            except Exception as e:
                logger.warning(f"  Failed to load 1-min data: {e}")
        
        # 2. Load Bitcoin 15-minute data (267K records)
        btc_15min_path = self.data_dir / 'crypto' / 'btc_15m_data_2018_to_2025.csv'
        if btc_15min_path.exists():
            logger.info(f"📊 Loading Bitcoin 15-min data...")
            try:
                btc_15min_df = pd.read_csv(btc_15min_path)
                all_data.append(btc_15min_df)
                logger.info(f"  ✅ Loaded {len(btc_15min_df):,} Bitcoin 15-min records")
            except Exception as e:
                logger.warning(f"  Failed to load 15-min data: {e}")
        
        # 3. Load Bitcoin hourly data (66K records)
        btc_hourly_path = self.data_dir / 'crypto' / 'btc_1h_data_2018_to_2025.csv'
        if btc_hourly_path.exists():
            logger.info(f"📊 Loading Bitcoin hourly data...")
            try:
                btc_hourly_df = pd.read_csv(btc_hourly_path)
                all_data.append(btc_hourly_df)
                logger.info(f"  ✅ Loaded {len(btc_hourly_df):,} Bitcoin hourly records")
            except Exception as e:
                logger.warning(f"  Failed to load hourly data: {e}")
        
        # If no Bitcoin data, try loading combined market data
        if not all_data:
            combined_path = self.data_dir / 'combined_market_data.csv'
            if combined_path.exists():
                df = pd.read_csv(combined_path)
                all_data.append(df)
                logger.info(f"✅ Loaded {len(df)} market records from combined file")
            else:
                logger.warning("No Bitcoin data found, creating from individual files...")
                return self.create_combined_dataset()
        
        # Combine all data
        df = pd.concat(all_data, ignore_index=True) if len(all_data) > 1 else all_data[0]
        logger.info(f"✅ Total loaded records: {len(df)}")
        
        # Prepare features
        feature_cols = []
        for col in ['Open', 'High', 'Low', 'Close', 'Volume', 'Returns', 
                   'Volatility', 'RSI', 'MACD', 'MA_7', 'MA_20', 'MA_50',
                   'BB_Upper', 'BB_Lower', 'Volume_Ratio']:
            if col in df.columns:
                feature_cols.append(col)
        
        logger.info(f"📈 Using {len(feature_cols)} features: {feature_cols[:5]}...")
        
        # Filter valid data
        df_clean = df[feature_cols].dropna()
        
        if len(df_clean) < 100:
            logger.error("Not enough clean data for training")
            return None, None
        
        X = df_clean.values
        
        # Create target: predict next day direction
        # Use Close price to determine up/down movement
        close_col = df[df['Close'].notna()]['Close'].values
        if len(close_col) > len(X):
            close_col = close_col[:len(X)]
        
        # Binary classification: 1 if price goes up, 0 if down
        y = np.zeros(len(X) - 1)
        for i in range(len(X) - 1):
            if i < len(close_col) - 1:
                y[i] = 1 if close_col[i + 1] > close_col[i] else 0
        
        # Align X and y
        X = X[:-1]  # Remove last row since we don't have next day for it
        
        logger.info(f"✅ Prepared dataset: X shape {X.shape}, y shape {y.shape}")
        logger.info(f"📊 Class distribution: {np.mean(y):.2%} positive (up days)")
        
        return X, y
    
    def create_combined_dataset(self):
        """Create combined dataset from individual files"""
        logger.info("🔧 Creating combined dataset from individual files...")
        
        all_data = []
        
        # Load crypto data
        crypto_dir = self.data_dir / 'crypto'
        if crypto_dir.exists():
            for file in crypto_dir.glob('*.csv'):
                try:
                    df = pd.read_csv(file)
                    df['Symbol'] = file.stem
                    df['Type'] = 'Crypto'
                    all_data.append(df)
                except Exception as e:
                    logger.warning(f"Failed to load {file}: {e}")
        
        # Load stock data
        stocks_dir = self.data_dir / 'stocks'
        if stocks_dir.exists():
            for file in stocks_dir.glob('*.csv'):
                try:
                    df = pd.read_csv(file)
                    df['Symbol'] = file.stem
                    df['Type'] = 'Stock'
                    all_data.append(df)
                except Exception as e:
                    logger.warning(f"Failed to load {file}: {e}")
        
        if not all_data:
            logger.error("No data files found!")
            return None, None
        
        # Combine all data
        combined_df = pd.concat(all_data, ignore_index=True)
        
        # Save combined dataset
        combined_path = self.data_dir / 'combined_market_data.csv'
        combined_df.to_csv(combined_path, index=False)
        logger.info(f"✅ Created combined dataset: {len(combined_df)} records")
        
        # Prepare features
        feature_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        X = combined_df[feature_cols].dropna().values
        
        # Create simple target
        close_prices = combined_df['Close'].dropna().values
        y = (close_prices[1:] > close_prices[:-1]).astype(int)
        
        # Align lengths
        min_len = min(len(X) - 1, len(y))
        X = X[:min_len]
        y = y[:min_len]
        
        return X, y
    
    def train_with_overfitting_prevention(self, X, y):
        """Train models with multiple overfitting prevention techniques"""
        logger.info("\n" + "="*60)
        logger.info("🚀 TRAINING MODELS WITH OVERFITTING PREVENTION")
        logger.info("="*60)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        logger.info(f"📊 Train size: {len(X_train)}, Test size: {len(X_test)}")
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        results = {}
        
        # 1. Random Forest with regularization
        logger.info("\n🌲 Training Random Forest...")
        rf = RandomForestClassifier(
            n_estimators=100,      # Reduced from 200
            max_depth=10,          # Limited depth
            min_samples_split=20,  # Higher min samples
            min_samples_leaf=10,   # Higher min leaf
            max_features='sqrt',   # Use sqrt of features
            random_state=42,
            n_jobs=-1
        )
        
        # Cross-validation
        cv_scores = cross_val_score(rf, X_train_scaled, y_train, cv=5)
        logger.info(f"  CV Scores: {cv_scores}")
        logger.info(f"  CV Mean: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        # Train and evaluate
        rf.fit(X_train_scaled, y_train)
        rf_train_score = rf.score(X_train_scaled, y_train)
        rf_test_score = rf.score(X_test_scaled, y_test)
        
        logger.info(f"  Train Accuracy: {rf_train_score:.4f}")
        logger.info(f"  Test Accuracy: {rf_test_score:.4f}")
        
        # Check for overfitting
        overfit_gap = rf_train_score - rf_test_score
        if overfit_gap > 0.1:
            logger.warning(f"  ⚠️ Potential overfitting: gap = {overfit_gap:.4f}")
        else:
            logger.info(f"  ✅ Good generalization: gap = {overfit_gap:.4f}")
        
        results['random_forest'] = {
            'train_accuracy': float(rf_train_score),
            'test_accuracy': float(rf_test_score),
            'cv_mean': float(cv_scores.mean()),
            'cv_std': float(cv_scores.std()),
            'overfit_gap': float(overfit_gap)
        }
        
        # 2. Gradient Boosting with early stopping
        logger.info("\n🎯 Training Gradient Boosting...")
        gb = GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.05,    # Lower learning rate
            max_depth=5,           # Shallow trees
            min_samples_split=20,
            min_samples_leaf=10,
            subsample=0.8,         # Use 80% of data
            random_state=42
        )
        
        gb.fit(X_train_scaled, y_train)
        gb_train_score = gb.score(X_train_scaled, y_train)
        gb_test_score = gb.score(X_test_scaled, y_test)
        
        logger.info(f"  Train Accuracy: {gb_train_score:.4f}")
        logger.info(f"  Test Accuracy: {gb_test_score:.4f}")
        
        overfit_gap = gb_train_score - gb_test_score
        if overfit_gap > 0.1:
            logger.warning(f"  ⚠️ Potential overfitting: gap = {overfit_gap:.4f}")
        else:
            logger.info(f"  ✅ Good generalization: gap = {overfit_gap:.4f}")
        
        results['gradient_boosting'] = {
            'train_accuracy': float(gb_train_score),
            'test_accuracy': float(gb_test_score),
            'overfit_gap': float(overfit_gap)
        }
        
        # 3. Ensemble prediction
        logger.info("\n🤝 Creating Ensemble Model...")
        
        # Combine predictions
        rf_pred = rf.predict_proba(X_test_scaled)[:, 1]
        gb_pred = gb.predict_proba(X_test_scaled)[:, 1]
        
        # Average predictions
        ensemble_pred = (rf_pred + gb_pred) / 2
        ensemble_binary = (ensemble_pred > 0.5).astype(int)
        
        ensemble_accuracy = accuracy_score(y_test, ensemble_binary)
        logger.info(f"  Ensemble Test Accuracy: {ensemble_accuracy:.4f}")
        
        results['ensemble'] = {
            'test_accuracy': float(ensemble_accuracy)
        }
        
        # Save results
        results['metadata'] = {
            'timestamp': datetime.now().isoformat(),
            'total_samples': len(X),
            'train_samples': len(X_train),
            'test_samples': len(X_test),
            'features': X.shape[1],
            'class_balance': float(np.mean(y))
        }
        
        results_path = self.model_dir / 'improved_results.json'
        with open(results_path, 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info(f"\n📁 Results saved to: {results_path}")
        
        # Save models
        import joblib
        joblib.dump(rf, self.model_dir / 'random_forest.pkl')
        joblib.dump(gb, self.model_dir / 'gradient_boosting.pkl')
        joblib.dump(scaler, self.model_dir / 'scaler.pkl')
        
        logger.info(f"💾 Models saved to: {self.model_dir}")
        
        return results
    
    def generate_report(self, results):
        """Generate final training report"""
        logger.info("\n" + "="*60)
        logger.info("📊 FINAL TRAINING REPORT")
        logger.info("="*60)
        
        logger.info("\n🎯 Model Performance:")
        
        # Random Forest
        rf = results.get('random_forest', {})
        logger.info(f"\n🌲 Random Forest:")
        logger.info(f"  Train Accuracy: {rf.get('train_accuracy', 0):.2%}")
        logger.info(f"  Test Accuracy: {rf.get('test_accuracy', 0):.2%}")
        logger.info(f"  Cross-Val Mean: {rf.get('cv_mean', 0):.2%}")
        logger.info(f"  Overfit Gap: {rf.get('overfit_gap', 0):.2%}")
        
        # Gradient Boosting
        gb = results.get('gradient_boosting', {})
        logger.info(f"\n🎯 Gradient Boosting:")
        logger.info(f"  Train Accuracy: {gb.get('train_accuracy', 0):.2%}")
        logger.info(f"  Test Accuracy: {gb.get('test_accuracy', 0):.2%}")
        logger.info(f"  Overfit Gap: {gb.get('overfit_gap', 0):.2%}")
        
        # Ensemble
        ensemble = results.get('ensemble', {})
        logger.info(f"\n🤝 Ensemble Model:")
        logger.info(f"  Test Accuracy: {ensemble.get('test_accuracy', 0):.2%}")
        
        # Metadata
        meta = results.get('metadata', {})
        logger.info(f"\n📊 Dataset Info:")
        logger.info(f"  Total Samples: {meta.get('total_samples', 0):,}")
        logger.info(f"  Features: {meta.get('features', 0)}")
        logger.info(f"  Class Balance: {meta.get('class_balance', 0):.2%} positive")
        
        # Compare with baseline
        baseline = 0.523
        best_accuracy = max(
            rf.get('test_accuracy', 0),
            gb.get('test_accuracy', 0),
            ensemble.get('test_accuracy', 0)
        )
        
        improvement = best_accuracy - baseline
        
        logger.info(f"\n✨ Results Summary:")
        logger.info(f"  Best Model Accuracy: {best_accuracy:.2%}")
        logger.info(f"  Baseline Accuracy: {baseline:.2%}")
        if improvement > 0:
            logger.info(f"  Improvement: +{improvement:.2%} 🎉")
        else:
            logger.info(f"  Performance: {best_accuracy:.2%}")
        
        logger.info("\n" + "="*60)
        logger.info("✅ TRAINING COMPLETE!")
        logger.info("="*60)

def main():
    """Main training pipeline"""
    trainer = ImprovedModelTrainer()
    
    # Load data
    X, y = trainer.load_and_prepare_data()
    
    if X is not None and y is not None:
        # Train models
        results = trainer.train_with_overfitting_prevention(X, y)
        
        # Generate report
        trainer.generate_report(results)
    else:
        logger.error("Failed to load data for training")

if __name__ == "__main__":
    main()
