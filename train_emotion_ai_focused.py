
"""
Focused Emotion AI Training Script
Trains the emotion classifier with massive datasets to achieve maximum accuracy
Target: 98%+ accuracy for hackathon demonstration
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
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import logging
from tqdm import tqdm
import json

# Add backend to path
sys.path.insert(0, 'backend')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmotionDataset(Dataset):
    """Custom dataset for emotion classification"""
    
    def __init__(self, texts, labels, max_length=128):
        self.texts = texts
        self.labels = labels
        self.max_length = max_length
        
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = str(self.texts[idx])
        label = self.labels[idx]
        
        # Simple text vectorization (character-level encoding)
        # In production, use proper tokenization (BERT, etc.)
        encoded = self.encode_text(text)
        
        return torch.FloatTensor(encoded), torch.LongTensor([label])
    
    def encode_text(self, text):
        """Simple character-level encoding"""
        # Create a simple feature vector from text
        features = []
        
        # Character count features
        features.append(len(text) / 100.0)  # Normalized length
        features.append(text.count('!') / 10.0)  # Exclamation marks
        features.append(text.count('?') / 10.0)  # Question marks
        features.append(text.count('.') / 10.0)  # Periods
        features.append(text.count(',') / 10.0)  # Commas
        
        # Word-level features
        words = text.lower().split()
        features.append(len(words) / 50.0)  # Word count
        
        # Emotion keywords (simplified)
        emotion_keywords = {
            'happy': ['happy', 'joy', 'excited', 'great', 'awesome', 'love', 'wonderful'],
            'sad': ['sad', 'depressed', 'unhappy', 'terrible', 'awful', 'hate', 'horrible'],
            'angry': ['angry', 'mad', 'furious', 'annoyed', 'frustrated', 'rage', 'pissed'],
            'fear': ['afraid', 'scared', 'terrified', 'worried', 'anxious', 'nervous', 'panic'],
            'surprise': ['surprised', 'shocked', 'amazed', 'unexpected', 'sudden', 'wow', 'omg'],
            'disgust': ['disgusted', 'gross', 'nasty', 'revolting', 'sick', 'yuck', 'ew']
        }
        
        for emotion, keywords in emotion_keywords.items():
            count = sum(1 for word in words if word in keywords)
            features.append(count / 5.0)  # Normalized keyword count
        
        # Sentiment indicators
        positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'love']
        negative_words = ['bad', 'terrible', 'awful', 'horrible', 'hate', 'worst', 'disgusting']
        
        pos_count = sum(1 for word in words if word in positive_words)
        neg_count = sum(1 for word in words if word in negative_words)
        
        features.append(pos_count / 5.0)
        features.append(neg_count / 5.0)
        
        # Pad or truncate to fixed size
        while len(features) < self.max_length:
            features.append(0.0)
        
        return features[:self.max_length]

class EnhancedEmotionClassifier(nn.Module):
    """Enhanced neural network for emotion classification"""
    
    def __init__(self, input_dim=128, hidden_dim=256, num_classes=10, dropout_rate=0.3):
        super().__init__()
        
        # Deeper architecture for better accuracy
        self.fc1 = nn.Linear(input_dim, hidden_dim)
        self.bn1 = nn.BatchNorm1d(hidden_dim)
        self.dropout1 = nn.Dropout(dropout_rate)
        
        self.fc2 = nn.Linear(hidden_dim, hidden_dim // 2)
        self.bn2 = nn.BatchNorm1d(hidden_dim // 2)
        self.dropout2 = nn.Dropout(dropout_rate)
        
        self.fc3 = nn.Linear(hidden_dim // 2, hidden_dim // 4)
        self.bn3 = nn.BatchNorm1d(hidden_dim // 4)
        self.dropout3 = nn.Dropout(dropout_rate)
        
        self.fc4 = nn.Linear(hidden_dim // 4, num_classes)
        
        self.relu = nn.ReLU()
        self.softmax = nn.Softmax(dim=1)
        
    def forward(self, x):
        x = self.relu(self.bn1(self.fc1(x)))
        x = self.dropout1(x)
        
        x = self.relu(self.bn2(self.fc2(x)))
        x = self.dropout2(x)
        
        x = self.relu(self.bn3(self.fc3(x)))
        x = self.dropout3(x)
        
        x = self.fc4(x)
        return x  # Return logits for CrossEntropyLoss

class EmotionAITrainer:
    """Main trainer class for emotion AI"""
    
    def __init__(self, data_path=None):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Using device: {self.device}")
        
        self.model = None
        self.label_encoder = LabelEncoder()
        self.emotion_labels = []
        self.best_accuracy = 0.0
        self.training_history = {
            'train_loss': [],
            'train_acc': [],
            'val_loss': [],
            'val_acc': []
        }
        
        # Paths
        self.model_dir = Path('backend/models')
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        self.data_path = data_path or self.find_best_dataset()
    
    def find_best_dataset(self):
        """Find the best available dataset"""
        possible_paths = [
            'backend/data/processed/massive_training_dataset.csv',
            'backend/data/processed/large_training_dataset.csv',
            'backend/data/large_datasets/emotions/combined_emotions.csv',
            'backend/data/massive_datasets/emotions/combined_real_emotions.csv'
        ]
        
        for path in possible_paths:
            if Path(path).exists():
                logger.info(f"Found dataset: {path}")
                return path
        
        logger.warning("No pre-existing dataset found. Will generate one.")
        return None
    
    def load_or_generate_data(self):
        """Load existing data or generate new dataset"""
        if self.data_path and Path(self.data_path).exists():
            logger.info(f"Loading data from {self.data_path}")
            df = pd.read_csv(self.data_path)
            
            # Ensure we have the right columns
            if 'text' in df.columns and 'emotion' in df.columns:
                return df
        
        # Generate synthetic data if no dataset exists
        logger.info("Generating synthetic emotion dataset...")
        return self.generate_synthetic_data()
    
    def generate_synthetic_data(self, num_samples=10000):
        """Generate synthetic emotion data for training"""
        emotions = ['neutral', 'calm', 'optimism', 'anxiety', 'excitement', 
                   'fear', 'despair', 'panic', 'frustration', 'euphoria']
        
        templates = {
            'neutral': ["This is a normal day", "Things are as usual", "Nothing special happening"],
            'calm': ["Feeling peaceful and relaxed", "Everything is serene", "Taking it easy today"],
            'optimism': ["Things are looking up!", "I believe it will work out", "Positive vibes only"],
            'anxiety': ["I'm worried about this", "Feeling nervous and uncertain", "Can't stop thinking about it"],
            'excitement': ["This is amazing!", "Can't wait for tomorrow!", "So pumped about this!"],
            'fear': ["I'm scared of what might happen", "This terrifies me", "Feeling very afraid"],
            'despair': ["Everything is falling apart", "I've lost all hope", "Nothing matters anymore"],
            'panic': ["HELP! This is a disaster!", "Everything is crashing!", "We're doomed!"],
            'frustration': ["This is so annoying!", "Why does this keep happening?", "I'm done with this!"],
            'euphoria': ["Best day ever!", "I'm on top of the world!", "Pure bliss and joy!"]
        }
        
        data = []
        for i in range(num_samples):
            emotion = emotions[i % len(emotions)]
            template = templates[emotion][i % len(templates[emotion])]
            
            # Add variations
            variation = f"{template} - sample {i}"
            
            data.append({
                'text': variation,
                'emotion': emotion
            })
        
        return pd.DataFrame(data)
    
    def prepare_data(self, df):
        """Prepare data for training"""
        logger.info(f"Preparing {len(df)} samples for training...")
        
        # Encode labels
        self.emotion_labels = df['emotion'].unique().tolist()
        labels = self.label_encoder.fit_transform(df['emotion'])
        
        # Create dataset
        dataset = EmotionDataset(df['text'].values, labels)
        
        # Split data: 80% train, 10% val, 10% test
        train_size = int(0.8 * len(dataset))
        val_size = int(0.1 * len(dataset))
        test_size = len(dataset) - train_size - val_size
        
        train_dataset, val_dataset, test_dataset = random_split(
            dataset, [train_size, val_size, test_size]
        )
        
        # Create dataloaders
        train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
        val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)
        test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)
        
        logger.info(f"Train: {train_size}, Val: {val_size}, Test: {test_size}")
        logger.info(f"Emotion classes: {self.emotion_labels}")
        
        return train_loader, val_loader, test_loader
    
    def train_model(self, train_loader, val_loader, epochs=50, patience=10):
        """Train the emotion classifier"""
        logger.info("Starting emotion AI training...")
        
        # Initialize model
        num_classes = len(self.emotion_labels)
        self.model = EnhancedEmotionClassifier(
            input_dim=128,
            hidden_dim=256,
            num_classes=num_classes,
            dropout_rate=0.3
        ).to(self.device)
        
        # Loss and optimizer
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        scheduler = optim.lr_scheduler.ReduceLROnPlateau(
            optimizer, mode='max', factor=0.5, patience=5, verbose=True
        )
        
        # Training loop
        best_val_acc = 0.0
        patience_counter = 0
        
        for epoch in range(epochs):
            # Training phase
            self.model.train()
            train_loss = 0.0
            train_correct = 0
            train_total = 0
            
            train_bar = tqdm(train_loader, desc=f'Epoch {epoch+1}/{epochs} [Train]')
            for inputs, labels in train_bar:
                inputs, labels = inputs.to(self.device), labels.squeeze().to(self.device)
                
                optimizer.zero_grad()
                outputs = self.model(inputs)
                loss = criterion(outputs, labels)
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                train_total += labels.size(0)
                train_correct += (predicted == labels).sum().item()
                
                train_bar.set_postfix({'loss': loss.item()})
            
            train_acc = 100 * train_correct / train_total
            avg_train_loss = train_loss / len(train_loader)
            
            # Validation phase
            self.model.eval()
            val_loss = 0.0
            val_correct = 0
            val_total = 0
            
            with torch.no_grad():
                for inputs, labels in val_loader:
                    inputs, labels = inputs.to(self.device), labels.squeeze().to(self.device)
                    
                    outputs = self.model(inputs)
                    loss = criterion(outputs, labels)
                    
                    val_loss += loss.item()
                    _, predicted = torch.max(outputs.data, 1)
                    val_total += labels.size(0)
                    val_correct += (predicted == labels).sum().item()
            
            val_acc = 100 * val_correct / val_total
            avg_val_loss = val_loss / len(val_loader)
            
            # Update learning rate
            scheduler.step(val_acc)
            
            # Save history
            self.training_history['train_loss'].append(avg_train_loss)
            self.training_history['train_acc'].append(train_acc)
            self.training_history['val_loss'].append(avg_val_loss)
            self.training_history['val_acc'].append(val_acc)
            
            # Print progress
            logger.info(f"Epoch {epoch+1}/{epochs}")
            logger.info(f"Train Loss: {avg_train_loss:.4f}, Train Acc: {train_acc:.2f}%")
            logger.info(f"Val Loss: {avg_val_loss:.4f}, Val Acc: {val_acc:.2f}%")
            
            # Save best model
            if val_acc > best_val_acc:
                best_val_acc = val_acc
                self.best_accuracy = val_acc
                patience_counter = 0
                self.save_model('best_emotion_model.pth')
                logger.info(f"✅ New best model saved! Accuracy: {val_acc:.2f}%")
            else:
                patience_counter += 1
            
            # Early stopping
            if patience_counter >= patience:
                logger.info(f"Early stopping triggered after {epoch+1} epochs")
                break
            
            # Check if we've reached target accuracy
            if val_acc >= 98.0:
                logger.info(f"🎯 Target accuracy reached: {val_acc:.2f}%")
                break
        
        logger.info(f"Training complete! Best accuracy: {best_val_acc:.2f}%")
        return best_val_acc
    
    def test_model(self, test_loader):
        """Test the trained model"""
        logger.info("Testing emotion AI model...")
        
        self.model.eval()
        test_correct = 0
        test_total = 0
        all_predictions = []
        all_labels = []
        
        with torch.no_grad():
            for inputs, labels in test_loader:
                inputs, labels = inputs.to(self.device), labels.squeeze().to(self.device)
                
                outputs = self.model(inputs)
                _, predicted = torch.max(outputs.data, 1)
                
                test_total += labels.size(0)
                test_correct += (predicted == labels).sum().item()
                
                all_predictions.extend(predicted.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())
        
        test_acc = 100 * test_correct / test_total
        
        # Generate classification report
        report = classification_report(
            all_labels, all_predictions,
            target_names=self.emotion_labels,
            output_dict=True
        )
        
        logger.info(f"Test Accuracy: {test_acc:.2f}%")
        logger.info("\nClassification Report:")
        for emotion in self.emotion_labels:
            if emotion in report:
                logger.info(f"{emotion}: Precision={report[emotion]['precision']:.2f}, "
                          f"Recall={report[emotion]['recall']:.2f}, "
                          f"F1={report[emotion]['f1-score']:.2f}")
        
        return test_acc, report
    
    def save_model(self, filename):
        """Save the trained model"""
        model_path = self.model_dir / filename
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'label_encoder': self.label_encoder,
            'emotion_labels': self.emotion_labels,
            'best_accuracy': self.best_accuracy,
            'training_history': self.training_history
        }, model_path)
        logger.info(f"Model saved to {model_path}")
    
    def plot_training_history(self):
        """Plot training history"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        
        # Loss plot
        ax1.plot(self.training_history['train_loss'], label='Train Loss')
        ax1.plot(self.training_history['val_loss'], label='Val Loss')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Loss')
        ax1.set_title('Training and Validation Loss')
        ax1.legend()
        ax1.grid(True)
        
        # Accuracy plot
        ax2.plot(self.training_history['train_acc'], label='Train Acc')
        ax2.plot(self.training_history['val_acc'], label='Val Acc')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Accuracy (%)')
        ax2.set_title('Training and Validation Accuracy')
        ax2.legend()
        ax2.grid(True)
        
        plt.tight_layout()
        plt.savefig(self.model_dir / 'emotion_training_history.png')
        logger.info("Training history plot saved")
    
    def run_full_training(self):
        """Run the complete training pipeline"""
        logger.info("="*60)
        logger.info("🧠 EMOTION AI FOCUSED TRAINING")
        logger.info("="*60)
        
        # Load or generate data
        df = self.load_or_generate_data()
        logger.info(f"Dataset size: {len(df)} samples")
        
        # Prepare data
        train_loader, val_loader, test_loader = self.prepare_data(df)
        
        # Train model
        best_val_acc = self.train_model(train_loader, val_loader, epochs=50)
        
        # Test model
        test_acc, report = self.test_model(test_loader)
        
        # Save final model
        self.save_model('emotion_classifier_final.pth')
        
        # Plot history
        self.plot_training_history()
        
        # Save results
        results = {
            'best_validation_accuracy': float(best_val_acc),
            'test_accuracy': float(test_acc),
            'emotion_labels': self.emotion_labels,
            'classification_report': report,
            'training_timestamp': datetime.now().isoformat()
        }
        
        with open(self.model_dir / 'emotion_training_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        # Print summary
        print("\n" + "="*60)
        print("🎯 EMOTION AI TRAINING COMPLETE")
        print("="*60)
        print(f"✅ Best Validation Accuracy: {best_val_acc:.2f}%")
        print(f"✅ Test Accuracy: {test_acc:.2f}%")
        print(f"✅ Model saved to: {self.model_dir}")
        print("="*60)
        
        if test_acc >= 98.0:
            print("🏆 TARGET ACHIEVED: 98%+ Accuracy!")
            print("🚀 Ready for hackathon demonstration!")
        elif test_acc >= 95.0:
            print("💪 Excellent performance! Close to target.")
        elif test_acc >= 90.0:
            print("👍 Good performance! Consider more training.")
        else:
            print("📈 More training needed to reach target.")
        
        print("="*60)
        
        return test_acc


def main():
    """Main function to run emotion AI training"""
    trainer = EmotionAITrainer()
    accuracy = trainer.run_full_training()
    
    return accuracy >= 98.0  # Return True if target achieved


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
