"""
Model Training Pipeline for Nexus Protocol
Trains emotion classifier and pattern recognition models using real data
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from pathlib import Path
import json
import logging
from datetime import datetime
import matplotlib.pyplot as plt
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.data.datasets.market_sentiment_dataset import MarketSentimentDataset
from src.consciousness.neural_networks.trained_emotion_classifier import TrainedEmotionClassifier

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ModelTrainer:
    """
    Trains and evaluates consciousness models
    """
    
    def __init__(self, model_dir: str = "backend/models/trained"):
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        # Model paths
        self.emotion_model_path = self.model_dir / "emotion_classifier.pth"
        self.pattern_model_path = self.model_dir / "pattern_recognizer.pth"
        self.training_history_path = self.model_dir / "training_history.json"
        
        # Training parameters
        self.batch_size = 32
        self.learning_rate = 0.001
        self.num_epochs = 100
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Initialize dataset
        self.dataset = MarketSentimentDataset()
        
    def prepare_data(self):
        """
        Load and prepare training data
        """
        logger.info("Loading training dataset...")
        
        # Check if dataset exists, if not generate it
        if not self.dataset.training_data_path.exists():
            logger.info("Dataset not found. Generating new dataset...")
            import asyncio
            from src.data.datasets.market_sentiment_dataset import generate_full_dataset
            asyncio.run(generate_full_dataset())
        
        # Load dataset
        X, y_emotions, y_patterns = self.dataset.load_training_dataset()
        
        # Split into train/test
        split_data = self.dataset.get_train_test_split(test_size=0.2)
        X_train, X_test, y_emotions_train, y_emotions_test, y_patterns_train, y_patterns_test = split_data
        
        # Convert to PyTorch tensors
        X_train_tensor = torch.FloatTensor(X_train)
        X_test_tensor = torch.FloatTensor(X_test)
        y_emotions_train_tensor = torch.FloatTensor(y_emotions_train)
        y_emotions_test_tensor = torch.FloatTensor(y_emotions_test)
        y_patterns_train_tensor = torch.FloatTensor(y_patterns_train)
        y_patterns_test_tensor = torch.FloatTensor(y_patterns_test)
        
        # Create DataLoaders
        train_dataset = TensorDataset(X_train_tensor, y_emotions_train_tensor, y_patterns_train_tensor)
        test_dataset = TensorDataset(X_test_tensor, y_emotions_test_tensor, y_patterns_test_tensor)
        
        train_loader = DataLoader(train_dataset, batch_size=self.batch_size, shuffle=True)
        test_loader = DataLoader(test_dataset, batch_size=self.batch_size, shuffle=False)
        
        logger.info(f"Data prepared: {len(X_train)} training samples, {len(X_test)} test samples")
        
        return train_loader, test_loader
    
    def train_emotion_classifier(self, train_loader, test_loader):
        """
        Train the emotion classifier model
        """
        logger.info("Training Emotion Classifier...")
        
        # Initialize model
        model = TrainedEmotionClassifier(input_dim=128, hidden_dim=256, num_classes=8)
        model = model.to(self.device)
        
        # Loss and optimizer
        criterion = nn.MSELoss()  # For multi-label regression
        optimizer = optim.Adam(model.parameters(), lr=self.learning_rate)
        scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=10, factor=0.5)
        
        # Training history
        history = {
            'train_loss': [],
            'test_loss': [],
            'train_accuracy': [],
            'test_accuracy': []
        }
        
        best_loss = float('inf')
        patience_counter = 0
        max_patience = 20
        
        for epoch in range(self.num_epochs):
            # Training phase
            model.train()
            train_loss = 0.0
            train_predictions = []
            train_targets = []
            
            for batch_X, batch_y_emotions, _ in train_loader:
                batch_X = batch_X.to(self.device)
                batch_y_emotions = batch_y_emotions.to(self.device)
                
                # Forward pass
                outputs = model(batch_X)
                loss = criterion(outputs, batch_y_emotions)
                
                # Backward pass
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
                train_predictions.extend(outputs.cpu().detach().numpy())
                train_targets.extend(batch_y_emotions.cpu().numpy())
            
            # Validation phase
            model.eval()
            test_loss = 0.0
            test_predictions = []
            test_targets = []
            
            with torch.no_grad():
                for batch_X, batch_y_emotions, _ in test_loader:
                    batch_X = batch_X.to(self.device)
                    batch_y_emotions = batch_y_emotions.to(self.device)
                    
                    outputs = model(batch_X)
                    loss = criterion(outputs, batch_y_emotions)
                    
                    test_loss += loss.item()
                    test_predictions.extend(outputs.cpu().numpy())
                    test_targets.extend(batch_y_emotions.cpu().numpy())
            
            # Calculate metrics
            avg_train_loss = train_loss / len(train_loader)
            avg_test_loss = test_loss / len(test_loader)
            
            # Calculate accuracy (for dominant emotion)
            train_acc = self._calculate_emotion_accuracy(train_predictions, train_targets)
            test_acc = self._calculate_emotion_accuracy(test_predictions, test_targets)
            
            history['train_loss'].append(avg_train_loss)
            history['test_loss'].append(avg_test_loss)
            history['train_accuracy'].append(train_acc)
            history['test_accuracy'].append(test_acc)
            
            # Learning rate scheduling
            scheduler.step(avg_test_loss)
            
            # Early stopping
            if avg_test_loss < best_loss:
                best_loss = avg_test_loss
                patience_counter = 0
                # Save best model
                torch.save({
                    'epoch': epoch,
                    'model_state_dict': model.state_dict(),
                    'optimizer_state_dict': optimizer.state_dict(),
                    'loss': best_loss,
                    'history': history
                }, self.emotion_model_path)
                logger.info(f"Saved best model with loss: {best_loss:.4f}")
            else:
                patience_counter += 1
                if patience_counter >= max_patience:
                    logger.info(f"Early stopping at epoch {epoch}")
                    break
            
            if epoch % 10 == 0:
                logger.info(f"Epoch {epoch}/{self.num_epochs} - "
                          f"Train Loss: {avg_train_loss:.4f}, Test Loss: {avg_test_loss:.4f}, "
                          f"Train Acc: {train_acc:.2%}, Test Acc: {test_acc:.2%}")
        
        logger.info("Emotion Classifier training complete!")
        return model, history
    
    def train_pattern_recognizer(self, train_loader, test_loader):
        """
        Train the pattern recognition model
        """
        logger.info("Training Pattern Recognizer...")
        
        # Simple pattern recognition network
        class PatternRecognizer(nn.Module):
            def __init__(self, input_dim=128, hidden_dim=64):
                super().__init__()
                self.fc1 = nn.Linear(input_dim, hidden_dim)
                self.fc2 = nn.Linear(hidden_dim, hidden_dim // 2)
                self.fc3 = nn.Linear(hidden_dim // 2, 1)
                self.relu = nn.ReLU()
                self.dropout = nn.Dropout(0.3)
                self.sigmoid = nn.Sigmoid()
                
            def forward(self, x):
                x = self.relu(self.fc1(x))
                x = self.dropout(x)
                x = self.relu(self.fc2(x))
                x = self.dropout(x)
                x = self.sigmoid(self.fc3(x))
                return x
        
        model = PatternRecognizer().to(self.device)
        
        # Loss and optimizer
        criterion = nn.BCELoss()
        optimizer = optim.Adam(model.parameters(), lr=self.learning_rate)
        
        history = {
            'train_loss': [],
            'test_loss': [],
            'train_accuracy': [],
            'test_accuracy': []
        }
        
        best_loss = float('inf')
        
        for epoch in range(self.num_epochs // 2):  # Fewer epochs for simpler model
            # Training phase
            model.train()
            train_loss = 0.0
            train_predictions = []
            train_targets = []
            
            for batch_X, _, batch_y_patterns in train_loader:
                batch_X = batch_X.to(self.device)
                batch_y_patterns = batch_y_patterns.to(self.device)
                
                outputs = model(batch_X)
                loss = criterion(outputs, batch_y_patterns)
                
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
                train_predictions.extend((outputs > 0.5).cpu().detach().numpy())
                train_targets.extend(batch_y_patterns.cpu().numpy())
            
            # Validation phase
            model.eval()
            test_loss = 0.0
            test_predictions = []
            test_targets = []
            
            with torch.no_grad():
                for batch_X, _, batch_y_patterns in test_loader:
                    batch_X = batch_X.to(self.device)
                    batch_y_patterns = batch_y_patterns.to(self.device)
                    
                    outputs = model(batch_X)
                    loss = criterion(outputs, batch_y_patterns)
                    
                    test_loss += loss.item()
                    test_predictions.extend((outputs > 0.5).cpu().numpy())
                    test_targets.extend(batch_y_patterns.cpu().numpy())
            
            # Calculate metrics
            avg_train_loss = train_loss / len(train_loader)
            avg_test_loss = test_loss / len(test_loader)
            
            train_acc = accuracy_score(train_targets, train_predictions)
            test_acc = accuracy_score(test_targets, test_predictions)
            
            history['train_loss'].append(avg_train_loss)
            history['test_loss'].append(avg_test_loss)
            history['train_accuracy'].append(train_acc)
            history['test_accuracy'].append(test_acc)
            
            # Save best model
            if avg_test_loss < best_loss:
                best_loss = avg_test_loss
                torch.save({
                    'epoch': epoch,
                    'model_state_dict': model.state_dict(),
                    'optimizer_state_dict': optimizer.state_dict(),
                    'loss': best_loss,
                    'history': history
                }, self.pattern_model_path)
            
            if epoch % 10 == 0:
                logger.info(f"Epoch {epoch} - "
                          f"Train Loss: {avg_train_loss:.4f}, Test Loss: {avg_test_loss:.4f}, "
                          f"Train Acc: {train_acc:.2%}, Test Acc: {test_acc:.2%}")
        
        logger.info("Pattern Recognizer training complete!")
        return model, history
    
    def _calculate_emotion_accuracy(self, predictions, targets):
        """
        Calculate accuracy for emotion predictions (dominant emotion)
        """
        pred_emotions = np.argmax(predictions, axis=1)
        target_emotions = np.argmax(targets, axis=1)
        return accuracy_score(target_emotions, pred_emotions)
    
    def plot_training_history(self, history, model_name):
        """
        Plot training history
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        
        # Loss plot
        ax1.plot(history['train_loss'], label='Train Loss')
        ax1.plot(history['test_loss'], label='Test Loss')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Loss')
        ax1.set_title(f'{model_name} - Loss')
        ax1.legend()
        ax1.grid(True)
        
        # Accuracy plot
        ax2.plot(history['train_accuracy'], label='Train Accuracy')
        ax2.plot(history['test_accuracy'], label='Test Accuracy')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Accuracy')
        ax2.set_title(f'{model_name} - Accuracy')
        ax2.legend()
        ax2.grid(True)
        
        plt.tight_layout()
        plt.savefig(self.model_dir / f'{model_name}_training_history.png')
        plt.show()
    
    def evaluate_models(self, test_loader):
        """
        Evaluate trained models on test set
        """
        logger.info("Evaluating models...")
        
        # Load best models
        emotion_checkpoint = torch.load(self.emotion_model_path)
        emotion_model = TrainedEmotionClassifier(input_dim=128, hidden_dim=256, num_classes=8)
        emotion_model.load_state_dict(emotion_checkpoint['model_state_dict'])
        emotion_model = emotion_model.to(self.device)
        emotion_model.eval()
        
        # Evaluate emotion classifier
        emotion_predictions = []
        emotion_targets = []
        
        with torch.no_grad():
            for batch_X, batch_y_emotions, _ in test_loader:
                batch_X = batch_X.to(self.device)
                outputs = emotion_model(batch_X)
                emotion_predictions.extend(outputs.cpu().numpy())
                emotion_targets.extend(batch_y_emotions.numpy())
        
        # Calculate detailed metrics
        emotion_predictions = np.array(emotion_predictions)
        emotion_targets = np.array(emotion_targets)
        
        # Dominant emotion accuracy
        pred_emotions = np.argmax(emotion_predictions, axis=1)
        target_emotions = np.argmax(emotion_targets, axis=1)
        
        emotion_accuracy = accuracy_score(target_emotions, pred_emotions)
        precision, recall, f1, _ = precision_recall_fscore_support(
            target_emotions, pred_emotions, average='weighted'
        )
        
        # Mean squared error for emotion intensities
        mse = np.mean((emotion_predictions - emotion_targets) ** 2)
        
        logger.info("\n" + "=" * 60)
        logger.info("EVALUATION RESULTS")
        logger.info("=" * 60)
        logger.info(f"\nEmotion Classifier:")
        logger.info(f"  - Accuracy: {emotion_accuracy:.2%}")
        logger.info(f"  - Precision: {precision:.2%}")
        logger.info(f"  - Recall: {recall:.2%}")
        logger.info(f"  - F1 Score: {f1:.2%}")
        logger.info(f"  - MSE: {mse:.4f}")
        
        # Save evaluation results
        results = {
            'emotion_classifier': {
                'accuracy': float(emotion_accuracy),
                'precision': float(precision),
                'recall': float(recall),
                'f1_score': float(f1),
                'mse': float(mse)
            },
            'timestamp': datetime.now().isoformat()
        }
        
        with open(self.model_dir / 'evaluation_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        return results
    
    def train_all_models(self):
        """
        Train all models in the pipeline
        """
        logger.info("=" * 60)
        logger.info("NEXUS PROTOCOL - MODEL TRAINING PIPELINE")
        logger.info("=" * 60)
        
        # Prepare data
        train_loader, test_loader = self.prepare_data()
        
        # Train emotion classifier
        emotion_model, emotion_history = self.train_emotion_classifier(train_loader, test_loader)
        self.plot_training_history(emotion_history, 'EmotionClassifier')
        
        # Train pattern recognizer
        pattern_model, pattern_history = self.train_pattern_recognizer(train_loader, test_loader)
        self.plot_training_history(pattern_history, 'PatternRecognizer')
        
        # Save training history
        with open(self.training_history_path, 'w') as f:
            json.dump({
                'emotion_classifier': emotion_history,
                'pattern_recognizer': pattern_history,
                'training_completed': datetime.now().isoformat()
            }, f, indent=2)
        
        # Evaluate models
        evaluation_results = self.evaluate_models(test_loader)
        
        logger.info("\n" + "=" * 60)
        logger.info("TRAINING COMPLETE!")
        logger.info("=" * 60)
        logger.info(f"\nModels saved to: {self.model_dir}")
        logger.info(f"  - Emotion Classifier: {self.emotion_model_path}")
        logger.info(f"  - Pattern Recognizer: {self.pattern_model_path}")
        logger.info(f"  - Training History: {self.training_history_path}")
        logger.info(f"  - Evaluation Results: {self.model_dir / 'evaluation_results.json'}")
        
        return emotion_model, pattern_model, evaluation_results

def main():
    """
    Main training script
    """
    trainer = ModelTrainer()
    
    # Check if models already exist
    if trainer.emotion_model_path.exists():
        response = input("Trained models already exist. Retrain? (y/n): ")
        if response.lower() != 'y':
            logger.info("Using existing models.")
            return
    
    # Train all models
    trainer.train_all_models()

if __name__ == "__main__":
    main()
