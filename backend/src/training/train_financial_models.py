"""
Advanced Model Training Pipeline with Overfitting Prevention
Trains models on financial datasets with regularization techniques
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset, random_split
from torch.optim.lr_scheduler import ReduceLROnPlateau, CosineAnnealingLR
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.model_selection import train_test_split, KFold
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, mean_squared_error
from pathlib import Path
import json
import logging
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AdvancedPatternRecognition(nn.Module):
    """
    Advanced pattern recognition with overfitting prevention
    """
    def __init__(self, input_dim: int = 128, hidden_dims: list = [256, 128, 64], 
                 output_dim: int = 16, dropout_rate: float = 0.4):
        super().__init__()
        
        # Build layers dynamically with batch normalization and dropout
        layers = []
        prev_dim = input_dim
        
        for hidden_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.BatchNorm1d(hidden_dim),
                nn.ReLU(),
                nn.Dropout(dropout_rate)
            ])
            prev_dim = hidden_dim
        
        # Output layer
        layers.append(nn.Linear(prev_dim, output_dim))
        
        self.network = nn.Sequential(*layers)
        
        # L2 regularization will be applied through weight_decay in optimizer
        
    def forward(self, x):
        return self.network(x)

class FinancialSentimentClassifier(nn.Module):
    """
    Financial sentiment classifier with attention mechanism
    """
    def __init__(self, vocab_size: int = 10000, embedding_dim: int = 128,
                 hidden_dim: int = 256, num_classes: int = 3, dropout_rate: float = 0.5):
        super().__init__()
        
        self.embedding = nn.Embedding(vocab_size, embedding_dim)
        self.lstm = nn.LSTM(embedding_dim, hidden_dim, num_layers=2, 
                           bidirectional=True, dropout=dropout_rate, batch_first=True)
        
        # Attention mechanism
        self.attention = nn.Linear(hidden_dim * 2, 1)
        
        # Classification layers with dropout
        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.BatchNorm1d(hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout_rate),
            nn.Linear(hidden_dim, num_classes)
        )
        
    def forward(self, x):
        # Embedding
        embedded = self.embedding(x)
        
        # LSTM
        lstm_out, _ = self.lstm(embedded)
        
        # Attention
        attention_weights = torch.softmax(self.attention(lstm_out), dim=1)
        attended = torch.sum(lstm_out * attention_weights, dim=1)
        
        # Classification
        output = self.classifier(attended)
        return output

class MarketRegimeClassifier(nn.Module):
    """
    Classify market regimes (Bull/Bear/Sideways) with ensemble approach
    """
    def __init__(self, input_dim: int = 64, dropout_rate: float = 0.3):
        super().__init__()
        
        # Multiple pathways for ensemble-like behavior
        self.price_pathway = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(dropout_rate),
            nn.Linear(128, 64)
        )
        
        self.volume_pathway = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(dropout_rate),
            nn.Linear(128, 64)
        )
        
        self.volatility_pathway = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(dropout_rate),
            nn.Linear(128, 64)
        )
        
        # Combine pathways
        self.combiner = nn.Sequential(
            nn.Linear(192, 128),  # 64 * 3 pathways
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(dropout_rate),
            nn.Linear(128, 3)  # Bull, Bear, Sideways
        )
        
    def forward(self, x):
        price_features = self.price_pathway(x)
        volume_features = self.volume_pathway(x)
        volatility_features = self.volatility_pathway(x)
        
        combined = torch.cat([price_features, volume_features, volatility_features], dim=1)
        output = self.combiner(combined)
        return output

class FinancialModelTrainer:
    """
    Advanced trainer with overfitting prevention techniques
    """
    
    def __init__(self, model_dir: str = "backend/models/financial"):
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")
        
        # Training hyperparameters with regularization
        self.batch_size = 64  # Larger batch size for better generalization
        self.learning_rate = 0.001
        self.weight_decay = 1e-4  # L2 regularization
        self.num_epochs = 200
        self.patience = 20  # Early stopping patience
        self.min_delta = 0.001  # Minimum improvement for early stopping
        
    def load_financial_data(self):
        """Load and preprocess financial datasets"""
        logger.info("Loading financial datasets...")
        
        data_dir = Path("backend/data/datasets/financial")
        
        all_features = []
        all_labels = []
        
        # Load Bitcoin data
        btc_path = data_dir / "crypto" / "bitcoin_historical.csv"
        if btc_path.exists():
            btc_df = pd.read_csv(btc_path, index_col=0)
            btc_df = btc_df.dropna()
            
            # Extract features
            feature_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            if 'Returns' in btc_df.columns:
                feature_cols.append('Returns')
            if 'Volatility' in btc_df.columns:
                feature_cols.append('Volatility')
            if 'RSI' in btc_df.columns:
                feature_cols.append('RSI')
            
            if len(btc_df) > 0:
                features = btc_df[feature_cols].values
                
                # Create labels based on price movement
                labels = (btc_df['Close'].pct_change() > 0).astype(int).values[1:]
                features = features[:-1]  # Align with labels
                
                all_features.append(features)
                all_labels.append(labels)
                logger.info(f"Loaded Bitcoin data: {features.shape}")
        
        # Load Ethereum data
        eth_path = data_dir / "crypto" / "ethereum_historical.csv"
        if eth_path.exists():
            eth_df = pd.read_csv(eth_path, index_col=0)
            eth_df = eth_df.dropna()
            
            feature_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            available_cols = [col for col in feature_cols if col in eth_df.columns]
            
            if len(eth_df) > 0 and available_cols:
                features = eth_df[available_cols].values
                labels = (eth_df['Close'].pct_change() > 0).astype(int).values[1:]
                features = features[:-1]
                
                # Pad features to match dimensions if needed
                if features.shape[1] < 8:
                    padding = np.zeros((features.shape[0], 8 - features.shape[1]))
                    features = np.hstack([features, padding])
                
                all_features.append(features)
                all_labels.append(labels)
                logger.info(f"Loaded Ethereum data: {features.shape}")
        
        # Load VIX data for volatility patterns
        vix_path = data_dir / "economic" / "vix_historical.csv"
        if vix_path.exists():
            vix_df = pd.read_csv(vix_path, index_col=0)
            vix_df = vix_df.dropna()
            
            if len(vix_df) > 0 and 'Close' in vix_df.columns:
                features = vix_df[['Open', 'High', 'Low', 'Close', 'Volume']].values
                
                # Create volatility regime labels
                vix_levels = vix_df['Close'].values
                labels = np.zeros(len(vix_levels) - 1)
                labels[vix_levels[1:] < 15] = 0  # Low volatility
                labels[(vix_levels[1:] >= 15) & (vix_levels[1:] < 25)] = 1  # Normal
                labels[vix_levels[1:] >= 25] = 2  # High volatility
                
                features = features[:-1]
                
                # Pad features
                if features.shape[1] < 8:
                    padding = np.zeros((features.shape[0], 8 - features.shape[1]))
                    features = np.hstack([features, padding])
                
                all_features.append(features)
                all_labels.append(labels.astype(int))
                logger.info(f"Loaded VIX data: {features.shape}")
        
        if not all_features:
            logger.warning("No financial data found. Creating synthetic data...")
            # Create synthetic data for demonstration
            all_features = [np.random.randn(1000, 8)]
            all_labels = [np.random.randint(0, 2, 1000)]
        
        # Combine all data
        X = np.vstack(all_features)
        y = np.hstack(all_labels)
        
        logger.info(f"Total samples: {X.shape[0]}, Features: {X.shape[1]}")
        
        return X, y
    
    def apply_data_augmentation(self, X, y, augmentation_factor=2):
        """Apply data augmentation to prevent overfitting"""
        logger.info("Applying data augmentation...")
        
        augmented_X = [X]
        augmented_y = [y]
        
        for _ in range(augmentation_factor - 1):
            # Add Gaussian noise
            noise = np.random.normal(0, 0.01, X.shape)
            X_noisy = X + noise
            augmented_X.append(X_noisy)
            augmented_y.append(y)
            
            # Random scaling
            scale = np.random.uniform(0.95, 1.05, (X.shape[0], 1))
            X_scaled = X * scale
            augmented_X.append(X_scaled)
            augmented_y.append(y)
        
        X_augmented = np.vstack(augmented_X)
        y_augmented = np.hstack(augmented_y)
        
        logger.info(f"Augmented data: {X_augmented.shape[0]} samples")
        
        return X_augmented, y_augmented
    
    def train_with_cross_validation(self, model, X, y, model_name):
        """Train with k-fold cross validation"""
        logger.info(f"Training {model_name} with 5-fold cross validation...")
        
        kfold = KFold(n_splits=5, shuffle=True, random_state=42)
        cv_scores = []
        
        for fold, (train_idx, val_idx) in enumerate(kfold.split(X)):
            logger.info(f"Fold {fold + 1}/5")
            
            X_train_fold = X[train_idx]
            y_train_fold = y[train_idx]
            X_val_fold = X[val_idx]
            y_val_fold = y[val_idx]
            
            # Scale features
            scaler = RobustScaler()  # Robust to outliers
            X_train_fold = scaler.fit_transform(X_train_fold)
            X_val_fold = scaler.transform(X_val_fold)
            
            # Convert to tensors
            X_train_tensor = torch.FloatTensor(X_train_fold)
            y_train_tensor = torch.LongTensor(y_train_fold)
            X_val_tensor = torch.FloatTensor(X_val_fold)
            y_val_tensor = torch.LongTensor(y_val_fold)
            
            # Create data loaders
            train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
            val_dataset = TensorDataset(X_val_tensor, y_val_tensor)
            
            train_loader = DataLoader(train_dataset, batch_size=self.batch_size, shuffle=True)
            val_loader = DataLoader(val_dataset, batch_size=self.batch_size, shuffle=False)
            
            # Train model for this fold
            fold_score = self._train_single_fold(model, train_loader, val_loader, fold)
            cv_scores.append(fold_score)
        
        avg_score = np.mean(cv_scores)
        std_score = np.std(cv_scores)
        
        logger.info(f"Cross-validation score: {avg_score:.4f} (+/- {std_score:.4f})")
        
        return avg_score, std_score
    
    def _train_single_fold(self, model, train_loader, val_loader, fold):
        """Train a single fold"""
        model = model.to(self.device)
        
        # Optimizer with L2 regularization (weight decay)
        optimizer = optim.AdamW(model.parameters(), 
                                lr=self.learning_rate, 
                                weight_decay=self.weight_decay)
        
        # Learning rate schedulers
        scheduler = ReduceLROnPlateau(optimizer, mode='min', patience=5, factor=0.5)
        
        # Loss function with label smoothing
        criterion = nn.CrossEntropyLoss(label_smoothing=0.1)
        
        best_val_loss = float('inf')
        patience_counter = 0
        
        for epoch in range(self.num_epochs):
            # Training phase
            model.train()
            train_loss = 0.0
            
            for batch_X, batch_y in train_loader:
                batch_X = batch_X.to(self.device)
                batch_y = batch_y.to(self.device)
                
                optimizer.zero_grad()
                outputs = model(batch_X)
                
                # Ensure outputs and targets have compatible shapes
                if outputs.shape[1] > torch.max(batch_y).item() + 1:
                    outputs = outputs[:, :torch.max(batch_y).item() + 1]
                
                loss = criterion(outputs, batch_y)
                
                # Add gradient clipping to prevent exploding gradients
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
                
                optimizer.step()
                train_loss += loss.item()
            
            # Validation phase
            model.eval()
            val_loss = 0.0
            val_predictions = []
            val_targets = []
            
            with torch.no_grad():
                for batch_X, batch_y in val_loader:
                    batch_X = batch_X.to(self.device)
                    batch_y = batch_y.to(self.device)
                    
                    outputs = model(batch_X)
                    
                    if outputs.shape[1] > torch.max(batch_y).item() + 1:
                        outputs = outputs[:, :torch.max(batch_y).item() + 1]
                    
                    loss = criterion(outputs, batch_y)
                    val_loss += loss.item()
                    
                    _, predicted = torch.max(outputs, 1)
                    val_predictions.extend(predicted.cpu().numpy())
                    val_targets.extend(batch_y.cpu().numpy())
            
            avg_train_loss = train_loss / len(train_loader)
            avg_val_loss = val_loss / len(val_loader)
            
            # Calculate validation accuracy
            val_accuracy = accuracy_score(val_targets, val_predictions)
            
            # Learning rate scheduling
            scheduler.step(avg_val_loss)
            
            # Early stopping
            if avg_val_loss < best_val_loss - self.min_delta:
                best_val_loss = avg_val_loss
                patience_counter = 0
            else:
                patience_counter += 1
                if patience_counter >= self.patience:
                    logger.info(f"Early stopping at epoch {epoch}")
                    break
            
            if epoch % 20 == 0:
                logger.info(f"Epoch {epoch}: Train Loss: {avg_train_loss:.4f}, "
                          f"Val Loss: {avg_val_loss:.4f}, Val Acc: {val_accuracy:.4f}")
        
        return val_accuracy
    
    def train_all_models(self):
        """Train all financial models with overfitting prevention"""
        logger.info("=" * 60)
        logger.info("🚀 TRAINING FINANCIAL MODELS WITH OVERFITTING PREVENTION")
        logger.info("=" * 60)
        
        # Load data
        X, y = self.load_financial_data()
        
        # Apply data augmentation
        X_augmented, y_augmented = self.apply_data_augmentation(X, y, augmentation_factor=2)
        
        # Ensure we have the right dimensions
        if X_augmented.shape[1] < 8:
            padding = np.zeros((X_augmented.shape[0], 8 - X_augmented.shape[1]))
            X_augmented = np.hstack([X_augmented, padding])
        
        results = {}
        
        # 1. Train Pattern Recognition Model
        logger.info("\n📊 Training Pattern Recognition Model...")
        pattern_model = AdvancedPatternRecognition(
            input_dim=X_augmented.shape[1],
            hidden_dims=[128, 64, 32],
            output_dim=3,  # Simplified to 3 classes
            dropout_rate=0.4
        )
        
        # Ensure labels are in valid range
        y_pattern = np.clip(y_augmented, 0, 2)
        
        pattern_score, pattern_std = self.train_with_cross_validation(
            pattern_model, X_augmented, y_pattern, "Pattern Recognition"
        )
        results['pattern_recognition'] = {
            'cv_score': pattern_score,
            'cv_std': pattern_std
        }
        
        # Save model
        torch.save({
            'model_state_dict': pattern_model.state_dict(),
            'cv_score': pattern_score,
            'cv_std': pattern_std,
            'timestamp': datetime.now().isoformat()
        }, self.model_dir / 'pattern_recognition.pth')
        
        # 2. Train Market Regime Classifier
        logger.info("\n📈 Training Market Regime Classifier...")
        regime_model = MarketRegimeClassifier(
            input_dim=X_augmented.shape[1],
            dropout_rate=0.3
        )
        
        # Create regime labels based on returns
        returns = np.diff(X_augmented[:, 3])  # Using Close prices
        y_regime = np.zeros(len(returns))
        y_regime[returns > 0.01] = 0  # Bull
        y_regime[returns < -0.01] = 2  # Bear
        y_regime[(returns >= -0.01) & (returns <= 0.01)] = 1  # Sideways
        
        # Align dimensions
        X_regime = X_augmented[:-1]
        
        regime_score, regime_std = self.train_with_cross_validation(
            regime_model, X_regime, y_regime.astype(int), "Market Regime"
        )
        results['market_regime'] = {
            'cv_score': regime_score,
            'cv_std': regime_std
        }
        
        # Save model
        torch.save({
            'model_state_dict': regime_model.state_dict(),
            'cv_score': regime_score,
            'cv_std': regime_std,
            'timestamp': datetime.now().isoformat()
        }, self.model_dir / 'market_regime_classifier.pth')
        
        # Generate training report
        self.generate_training_report(results)
        
        logger.info("\n" + "=" * 60)
        logger.info("✅ TRAINING COMPLETE WITH OVERFITTING PREVENTION!")
        logger.info("=" * 60)
        
        return results
    
    def generate_training_report(self, results):
        """Generate comprehensive training report"""
        report = {
            'training_timestamp': datetime.now().isoformat(),
            'device': str(self.device),
            'hyperparameters': {
                'batch_size': self.batch_size,
                'learning_rate': self.learning_rate,
                'weight_decay': self.weight_decay,
                'num_epochs': self.num_epochs,
                'early_stopping_patience': self.patience
            },
            'overfitting_prevention': {
                'techniques': [
                    'Dropout layers (0.3-0.5)',
                    'Batch Normalization',
                    'L2 Regularization (weight decay)',
                    'Early Stopping',
                    'Data Augmentation',
                    'K-Fold Cross Validation',
                    'Label Smoothing',
                    'Gradient Clipping',
                    'Learning Rate Scheduling',
                    'Robust Scaling'
                ]
            },
            'model_results': results
        }
        
        # Save report
        report_path = self.model_dir / 'training_report.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        # Print summary
        logger.info("\n📊 TRAINING SUMMARY:")
        logger.info("-" * 40)
        for model_name, metrics in results.items():
            logger.info(f"{model_name}:")
            logger.info(f"  CV Score: {metrics['cv_score']:.4f} (+/- {metrics['cv_std']:.4f})")
        logger.info("-" * 40)
        logger.info(f"Report saved to: {report_path}")

def main():
    """Main training script"""
    trainer = FinancialModelTrainer()
    results = trainer.train_all_models()
    return results

if __name__ == "__main__":
    main()
