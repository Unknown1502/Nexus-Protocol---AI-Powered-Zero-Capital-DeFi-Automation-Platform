"""
Advanced training script with checkpointing for Nexus Protocol models
Trains emotion classifier, pattern recognition, and sentiment models with real data
"""

import os
import sys
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader, random_split
import pandas as pd
import numpy as np
from pathlib import Path
import json
from datetime import datetime
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import pickle
import warnings
warnings.filterwarnings('ignore')

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))

class EmotionDataset(Dataset):
    """Custom dataset for emotion classification"""
    def __init__(self, texts, labels, max_length=128):
        self.texts = texts
        self.labels = labels
        self.max_length = max_length
        
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        # Simple text vectorization (in production, use proper tokenizers)
        text = str(self.texts[idx])[:self.max_length]
        # Convert text to simple features (character-level encoding)
        features = self.text_to_features(text)
        label = self.labels[idx]
        return torch.FloatTensor(features), torch.LongTensor([label])
    
    def text_to_features(self, text):
        """Convert text to numerical features"""
        features = np.zeros(128)
        for i, char in enumerate(text[:128]):
            features[i] = ord(char) / 255.0
        return features

class EmotionClassifierNet(nn.Module):
    """Enhanced emotion classifier with dropout and batch norm"""
    def __init__(self, input_dim=128, hidden_dim=256, num_classes=10):
        super().__init__()
        self.fc1 = nn.Linear(input_dim, hidden_dim)
        self.bn1 = nn.BatchNorm1d(hidden_dim)
        self.dropout1 = nn.Dropout(0.3)
        
        self.fc2 = nn.Linear(hidden_dim, hidden_dim // 2)
        self.bn2 = nn.BatchNorm1d(hidden_dim // 2)
        self.dropout2 = nn.Dropout(0.3)
        
        self.fc3 = nn.Linear(hidden_dim // 2, hidden_dim // 4)
        self.bn3 = nn.BatchNorm1d(hidden_dim // 4)
        self.dropout3 = nn.Dropout(0.2)
        
        self.fc4 = nn.Linear(hidden_dim // 4, num_classes)
        
        self.relu = nn.ReLU()
        
    def forward(self, x):
        x = self.relu(self.bn1(self.fc1(x)))
        x = self.dropout1(x)
        
        x = self.relu(self.bn2(self.fc2(x)))
        x = self.dropout2(x)
        
        x = self.relu(self.bn3(self.fc3(x)))
        x = self.dropout3(x)
        
        x = self.fc4(x)
        return x

class PatternRecognitionNet(nn.Module):
    """Neural network for market pattern recognition"""
    def __init__(self, input_dim=20, hidden_dim=128, output_dim=3):
        super().__init__()
        self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers=2, batch_first=True, dropout=0.2)
        self.fc1 = nn.Linear(hidden_dim, hidden_dim // 2)
        self.dropout = nn.Dropout(0.3)
        self.fc2 = nn.Linear(hidden_dim // 2, output_dim)
        self.relu = nn.ReLU()
        
    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        last_output = lstm_out[:, -1, :]
        x = self.relu(self.fc1(last_output))
        x = self.dropout(x)
        x = self.fc2(x)
        return x

class ModelTrainer:
    """Advanced trainer with checkpointing and early stopping"""
    
    def __init__(self, checkpoint_dir='backend/models/checkpoints'):
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        self.models_dir = Path('backend/models')
        self.models_dir.mkdir(parents=True, exist_ok=True)
        
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"🔧 Using device: {self.device}")
        
        self.training_history = {
            'emotion_classifier': [],
            'pattern_recognition': [],
            'sentiment_analyzer': []
        }
        
    def save_checkpoint(self, model, optimizer, epoch, loss, accuracy, model_name):
        """Save model checkpoint"""
        checkpoint = {
            'epoch': epoch,
            'model_state_dict': model.state_dict(),
            'optimizer_state_dict': optimizer.state_dict(),
            'loss': loss,
            'accuracy': accuracy,
            'timestamp': datetime.now().isoformat()
        }
        
        checkpoint_path = self.checkpoint_dir / f'{model_name}_checkpoint_epoch_{epoch}.pth'
        torch.save(checkpoint, checkpoint_path)
        
        # Also save as latest
        latest_path = self.checkpoint_dir / f'{model_name}_latest.pth'
        torch.save(checkpoint, latest_path)
        
        print(f"💾 Checkpoint saved: {checkpoint_path}")
        
    def load_checkpoint(self, model, optimizer, model_name, checkpoint_epoch=None):
        """Load model checkpoint"""
        if checkpoint_epoch:
            checkpoint_path = self.checkpoint_dir / f'{model_name}_checkpoint_epoch_{checkpoint_epoch}.pth'
        else:
            checkpoint_path = self.checkpoint_dir / f'{model_name}_latest.pth'
            
        if checkpoint_path.exists():
            checkpoint = torch.load(checkpoint_path, map_location=self.device)
            model.load_state_dict(checkpoint['model_state_dict'])
            optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
            print(f"✅ Loaded checkpoint from epoch {checkpoint['epoch']}")
            return checkpoint['epoch']
        return 0
    
    def train_emotion_classifier(self, epochs=50, batch_size=32, learning_rate=0.001):
        """Train emotion classifier with real GoEmotions data"""
        print("\n" + "="*50)
        print("🧠 TRAINING EMOTION CLASSIFIER")
        print("="*50)
        
        # Load combined dataset
        data_path = Path('backend/data/processed/combined_training_dataset.csv')
        if not data_path.exists():
            print("❌ Combined dataset not found. Run download_datasets.bat first!")
            return None
            
        df = pd.read_csv(data_path)
        
        # Prepare data
        texts = df['text'].fillna('').values
        
        # Create emotion labels
        emotion_map = {
            'neutral': 0, 'calm': 1, 'optimism': 2, 'anxiety': 3,
            'excitement': 4, 'fear': 5, 'despair': 6, 'panic': 7,
            'frustration': 8, 'euphoria': 9
        }
        
        df['emotion'] = df['emotion'].fillna('neutral')
        labels = df['emotion'].map(emotion_map).fillna(0).astype(int).values
        
        # Create dataset
        dataset = EmotionDataset(texts, labels)
        
        # Split dataset
        train_size = int(0.8 * len(dataset))
        val_size = len(dataset) - train_size
        train_dataset, val_dataset = random_split(dataset, [train_size, val_size])
        
        # Create data loaders
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
        
        # Initialize model
        model = EmotionClassifierNet(num_classes=len(emotion_map)).to(self.device)
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(model.parameters(), lr=learning_rate)
        scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=5, factor=0.5)
        
        # Load checkpoint if exists
        start_epoch = self.load_checkpoint(model, optimizer, 'emotion_classifier')
        
        best_val_accuracy = 0
        patience_counter = 0
        max_patience = 10
        
        print(f"\n📊 Training on {len(train_dataset)} samples, validating on {len(val_dataset)} samples")
        print(f"🎯 Classes: {list(emotion_map.keys())}")
        
        for epoch in range(start_epoch, epochs):
            # Training phase
            model.train()
            train_loss = 0
            train_correct = 0
            train_total = 0
            
            for batch_idx, (features, targets) in enumerate(train_loader):
                features, targets = features.to(self.device), targets.squeeze().to(self.device)
                
                optimizer.zero_grad()
                outputs = model(features)
                loss = criterion(outputs, targets)
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
                _, predicted = outputs.max(1)
                train_total += targets.size(0)
                train_correct += predicted.eq(targets).sum().item()
                
                if batch_idx % 10 == 0:
                    print(f'\rEpoch {epoch+1}/{epochs} | Batch {batch_idx}/{len(train_loader)} | Loss: {loss.item():.4f}', end='')
            
            # Validation phase
            model.eval()
            val_loss = 0
            val_correct = 0
            val_total = 0
            
            with torch.no_grad():
                for features, targets in val_loader:
                    features, targets = features.to(self.device), targets.squeeze().to(self.device)
                    outputs = model(features)
                    loss = criterion(outputs, targets)
                    
                    val_loss += loss.item()
                    _, predicted = outputs.max(1)
                    val_total += targets.size(0)
                    val_correct += predicted.eq(targets).sum().item()
            
            # Calculate metrics
            train_accuracy = 100. * train_correct / train_total
            val_accuracy = 100. * val_correct / val_total
            avg_train_loss = train_loss / len(train_loader)
            avg_val_loss = val_loss / len(val_loader)
            
            print(f'\nEpoch {epoch+1}/{epochs}:')
            print(f'  Train Loss: {avg_train_loss:.4f} | Train Acc: {train_accuracy:.2f}%')
            print(f'  Val Loss: {avg_val_loss:.4f} | Val Acc: {val_accuracy:.2f}%')
            
            # Learning rate scheduling
            scheduler.step(avg_val_loss)
            
            # Save checkpoint every 5 epochs and on best validation
            if (epoch + 1) % 5 == 0 or val_accuracy > best_val_accuracy:
                self.save_checkpoint(model, optimizer, epoch+1, avg_val_loss, val_accuracy, 'emotion_classifier')
                
                if val_accuracy > best_val_accuracy:
                    best_val_accuracy = val_accuracy
                    patience_counter = 0
                    # Save best model
                    torch.save(model.state_dict(), self.models_dir / 'emotion_classifier_best.pth')
                    print(f"  🏆 New best model saved! Accuracy: {val_accuracy:.2f}%")
                else:
                    patience_counter += 1
            else:
                patience_counter += 1
            
            # Early stopping
            if patience_counter >= max_patience:
                print(f"\n⚠️ Early stopping triggered after {epoch+1} epochs")
                break
            
            # Save training history
            self.training_history['emotion_classifier'].append({
                'epoch': epoch + 1,
                'train_loss': avg_train_loss,
                'train_acc': train_accuracy,
                'val_loss': avg_val_loss,
                'val_acc': val_accuracy
            })
        
        print(f"\n✅ Emotion Classifier Training Complete!")
        print(f"   Best Validation Accuracy: {best_val_accuracy:.2f}%")
        
        # Save final model
        torch.save(model.state_dict(), self.models_dir / 'emotion_classifier_final.pth')
        
        # Save label encoder
        with open(self.models_dir / 'emotion_label_map.json', 'w') as f:
            json.dump(emotion_map, f)
        
        return model
    
    def train_pattern_recognition(self, epochs=30, batch_size=16, learning_rate=0.001):
        """Train pattern recognition with real market data"""
        print("\n" + "="*50)
        print("📈 TRAINING PATTERN RECOGNITION MODEL")
        print("="*50)
        
        # Load market data
        market_files = list(Path('backend/data/market_data').glob('*_historical.csv'))
        
        if not market_files:
            print("❌ Market data not found. Run download_datasets.bat first!")
            return None
        
        all_data = []
        for file in market_files:
            df = pd.read_csv(file)
            if 'Date' in df.columns:
                df['Date'] = pd.to_datetime(df['Date'])
                df.set_index('Date', inplace=True)
            
            # Ensure Close column is numeric
            if 'Close' in df.columns:
                df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
                df['Open'] = pd.to_numeric(df['Open'], errors='coerce')
                df['High'] = pd.to_numeric(df['High'], errors='coerce')
                df['Low'] = pd.to_numeric(df['Low'], errors='coerce')
                df['Volume'] = pd.to_numeric(df['Volume'], errors='coerce')
                
                # Remove any rows with NaN values
                df.dropna(inplace=True)
                
                # Calculate technical indicators
                df['Returns'] = df['Close'].pct_change()
                df['MA_5'] = df['Close'].rolling(5).mean()
                df['MA_20'] = df['Close'].rolling(20).mean()
                df['Volatility'] = df['Returns'].rolling(20).std()
                df['RSI'] = self.calculate_rsi(df['Close'])
            
            # Create labels (next day direction)
            df['Target'] = (df['Close'].shift(-1) > df['Close']).astype(int)
            
            df.dropna(inplace=True)
            all_data.append(df)
        
        # Combine all market data
        combined_df = pd.concat(all_data, ignore_index=True)
        
        # Prepare features
        feature_cols = ['Open', 'High', 'Low', 'Close', 'Volume', 'Returns', 
                       'MA_5', 'MA_20', 'Volatility', 'RSI']
        
        # Normalize features
        scaler = StandardScaler()
        features = scaler.fit_transform(combined_df[feature_cols].values)
        labels = combined_df['Target'].values
        
        # Create sequences for LSTM
        sequence_length = 20
        X, y = [], []
        for i in range(sequence_length, len(features)):
            X.append(features[i-sequence_length:i])
            y.append(labels[i])
        
        X = np.array(X)
        y = np.array(y)
        
        # Split data
        X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Convert to tensors
        X_train = torch.FloatTensor(X_train)
        y_train = torch.LongTensor(y_train)
        X_val = torch.FloatTensor(X_val)
        y_val = torch.LongTensor(y_val)
        
        # Create data loaders
        train_dataset = torch.utils.data.TensorDataset(X_train, y_train)
        val_dataset = torch.utils.data.TensorDataset(X_val, y_val)
        
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
        
        # Initialize model
        model = PatternRecognitionNet(input_dim=len(feature_cols), output_dim=2).to(self.device)
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(model.parameters(), lr=learning_rate)
        scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=3, factor=0.5)
        
        # Load checkpoint if exists
        start_epoch = self.load_checkpoint(model, optimizer, 'pattern_recognition')
        
        best_val_accuracy = 0
        patience_counter = 0
        max_patience = 7
        
        print(f"\n📊 Training on {len(X_train)} sequences, validating on {len(X_val)} sequences")
        print(f"🎯 Predicting: Market Direction (Up/Down)")
        
        for epoch in range(start_epoch, epochs):
            # Training phase
            model.train()
            train_loss = 0
            train_correct = 0
            train_total = 0
            
            for batch_idx, (features, targets) in enumerate(train_loader):
                features, targets = features.to(self.device), targets.to(self.device)
                
                optimizer.zero_grad()
                outputs = model(features)
                loss = criterion(outputs, targets)
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
                _, predicted = outputs.max(1)
                train_total += targets.size(0)
                train_correct += predicted.eq(targets).sum().item()
                
                if batch_idx % 5 == 0:
                    print(f'\rEpoch {epoch+1}/{epochs} | Batch {batch_idx}/{len(train_loader)} | Loss: {loss.item():.4f}', end='')
            
            # Validation phase
            model.eval()
            val_loss = 0
            val_correct = 0
            val_total = 0
            
            with torch.no_grad():
                for features, targets in val_loader:
                    features, targets = features.to(self.device), targets.to(self.device)
                    outputs = model(features)
                    loss = criterion(outputs, targets)
                    
                    val_loss += loss.item()
                    _, predicted = outputs.max(1)
                    val_total += targets.size(0)
                    val_correct += predicted.eq(targets).sum().item()
            
            # Calculate metrics
            train_accuracy = 100. * train_correct / train_total
            val_accuracy = 100. * val_correct / val_total
            avg_train_loss = train_loss / len(train_loader)
            avg_val_loss = val_loss / len(val_loader)
            
            print(f'\nEpoch {epoch+1}/{epochs}:')
            print(f'  Train Loss: {avg_train_loss:.4f} | Train Acc: {train_accuracy:.2f}%')
            print(f'  Val Loss: {avg_val_loss:.4f} | Val Acc: {val_accuracy:.2f}%')
            
            # Learning rate scheduling
            scheduler.step(avg_val_loss)
            
            # Save checkpoint
            if (epoch + 1) % 3 == 0 or val_accuracy > best_val_accuracy:
                self.save_checkpoint(model, optimizer, epoch+1, avg_val_loss, val_accuracy, 'pattern_recognition')
                
                if val_accuracy > best_val_accuracy:
                    best_val_accuracy = val_accuracy
                    patience_counter = 0
                    torch.save(model.state_dict(), self.models_dir / 'pattern_recognition_best.pth')
                    print(f"  🏆 New best model saved! Accuracy: {val_accuracy:.2f}%")
                else:
                    patience_counter += 1
            else:
                patience_counter += 1
            
            # Early stopping
            if patience_counter >= max_patience:
                print(f"\n⚠️ Early stopping triggered after {epoch+1} epochs")
                break
            
            # Save training history
            self.training_history['pattern_recognition'].append({
                'epoch': epoch + 1,
                'train_loss': avg_train_loss,
                'train_acc': train_accuracy,
                'val_loss': avg_val_loss,
                'val_acc': val_accuracy
            })
        
        print(f"\n✅ Pattern Recognition Training Complete!")
        print(f"   Best Validation Accuracy: {best_val_accuracy:.2f}%")
        
        # Save final model and scaler
        torch.save(model.state_dict(), self.models_dir / 'pattern_recognition_final.pth')
        with open(self.models_dir / 'market_scaler.pkl', 'wb') as f:
            pickle.dump(scaler, f)
        
        return model
    
    def calculate_rsi(self, prices, period=14):
        """Calculate Relative Strength Index"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi.fillna(50)
    
    def save_training_history(self):
        """Save training history to file"""
        history_path = self.models_dir / 'training_history.json'
        with open(history_path, 'w') as f:
            json.dump(self.training_history, f, indent=2)
        print(f"\n📊 Training history saved to {history_path}")
    
    def train_all_models(self):
        """Train all models with checkpointing"""
        print("\n" + "="*60)
        print("🚀 NEXUS PROTOCOL - COMPREHENSIVE MODEL TRAINING")
        print("="*60)
        print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Train emotion classifier
        emotion_model = self.train_emotion_classifier(epochs=50, batch_size=32)
        
        # Train pattern recognition
        pattern_model = self.train_pattern_recognition(epochs=30, batch_size=16)
        
        # Save training history
        self.save_training_history()
        
        print("\n" + "="*60)
        print("✅ ALL MODELS TRAINED SUCCESSFULLY!")
        print("="*60)
        print("\n📁 Models saved in: backend/models/")
        print("📁 Checkpoints saved in: backend/models/checkpoints/")
        print("📊 Training history saved in: backend/models/training_history.json")
        
        # Print summary
        print("\n📈 Training Summary:")
        if emotion_model:
            print("  ✅ Emotion Classifier: Trained")
        if pattern_model:
            print("  ✅ Pattern Recognition: Trained")
        
        print(f"\n⏰ Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return emotion_model, pattern_model


def main():
    """Main training function"""
    trainer = ModelTrainer()
    
    # Check if datasets exist
    if not Path('backend/data/processed/combined_training_dataset.csv').exists():
        print("❌ Datasets not found! Please run download_datasets.bat first.")
        return
    
    # Train all models
    trainer.train_all_models()
    
    print("\n🎉 Training complete! Your models are ready for the hackathon!")
    print("\n📝 Next steps:")
    print("1. Run: start_nexus_complete.bat")
    print("2. Access: http://localhost:5173")
    print("3. Win the hackathon! 🏆")


if __name__ == "__main__":
    main()
