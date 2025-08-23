"""
Intuition Network - Neural network for intuitive decision making
"""

import logging
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import asyncio
import torch
import torch.nn as nn
import torch.optim as optim

logger = logging.getLogger(__name__)

class IntuitionNeuralNetwork(nn.Module):
    """Neural network for intuition generation"""
    
    def __init__(self, input_size=50, hidden_size=128, output_size=10):
        super(IntuitionNeuralNetwork, self).__init__()
        
        self.layer1 = nn.Linear(input_size, hidden_size)
        self.layer2 = nn.Linear(hidden_size, hidden_size // 2)
        self.layer3 = nn.Linear(hidden_size // 2, hidden_size // 4)
        self.layer4 = nn.Linear(hidden_size // 4, output_size)
        
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.2)
        self.sigmoid = nn.Sigmoid()
    
    def forward(self, x):
        x = self.relu(self.layer1(x))
        x = self.dropout(x)
        x = self.relu(self.layer2(x))
        x = self.dropout(x)
        x = self.relu(self.layer3(x))
        x = self.sigmoid(self.layer4(x))
        return x

class IntuitionNetwork:
    """
    Advanced intuition system using neural networks and pattern learning
    """
    
    def __init__(self):
        self.neural_network = None
        self.optimizer = None
        self.criterion = None
        self.experience_buffer = []
        self.is_initialized = False
        self.learning_rate = 0.001
        
    async def initialize(self):
        """Initialize intuition network"""
        try:
            logger.info("🔮 Initializing IntuitionNetwork...")
            
            # Initialize neural network
            self.neural_network = IntuitionNeuralNetwork()
            self.optimizer = optim.Adam(self.neural_network.parameters(), 
                                      lr=self.learning_rate)
            self.criterion = nn.MSELoss()
            
            # Load pre-trained weights if available
            await self._load_pretrained_weights()
            
            self.is_initialized = True
            logger.info("✅ IntuitionNetwork initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Error initializing IntuitionNetwork: {e}")
            raise
    
    async def generate_intuition(self, context: Dict[str, Any]) -> Dict[str, float]:
        """
        Generate intuitive insights based on context
        Returns: Dict with intuition strength and direction
        """
        try:
            # Prepare input features
            features = self._prepare_features(context)
            
            # Convert to tensor
            input_tensor = torch.FloatTensor(features).unsqueeze(0)
            
            # Generate intuition
            with torch.no_grad():
                output = self.neural_network(input_tensor)
            
            # Convert to intuition dict
            intuition = {
                'strength': float(output[0][0]),
                'direction': 'bullish' if output[0][1] > 0.5 else 'bearish',
                'confidence': float(output[0][2]),
                'urgency': float(output[0][3]),
                'pattern_match': float(output[0][4]),
                'market_feel': float(output[0][5]),
                'risk_sense': float(output[0][6]),
                'opportunity_sense': float(output[0][7]),
                'timing_sense': float(output[0][8]),
                'overall_gut': float(output[0][9])
            }
            
            # Normalize values
            intuition = self._normalize_intuition(intuition)
            
            return intuition
            
        except Exception as e:
            logger.error(f"❌ Error generating intuition: {e}")
            return self._get_default_intuition()
    
    def _prepare_features(self, context: Dict[str, Any]) -> List[float]:
        """Prepare features for neural network input"""
        features = []
        
        # Market data features
        market_data = context.get('market_data', {})
        features.extend([
            market_data.get('price_change_24h', 0),
            market_data.get('volume_change_24h', 0),
            market_data.get('volatility', 0),
            market_data.get('momentum', 0),
            market_data.get('rsi', 50) / 100,
            market_data.get('macd', 0),
            market_data.get('bollinger_position', 0)
        ])
        
        # Emotion features
        emotions = context.get('emotions', {})
        emotion_features = [
            emotions.get('fear', 0),
            emotions.get('greed', 0),
            emotions.get('confidence', 0),
            emotions.get('anxiety', 0),
            emotions.get('excitement', 0),
            emotions.get('neutral', 0)
        ]
        features.extend(emotion_features)
        
        # Pattern features
        patterns = context.get('patterns', {})
        features.extend([
            patterns.get('confidence', 0),
            patterns.get('strength', 0),
            patterns.get('clarity', 0),
            1.0 if patterns.get('primary_pattern') == 'bullish' else 0.0,
            1.0 if patterns.get('primary_pattern') == 'bearish' else 0.0
        ])
        
        # Experience features
        experience_count = context.get('entity_experience', 0)
        features.extend([
            min(experience_count / 100, 1.0),  # Normalized experience
            np.log1p(experience_count) / 10    # Log-scaled experience
        ])
        
        # Time-based features
        now = datetime.now()
        features.extend([
            now.hour / 24,  # Time of day
            now.weekday() / 7,  # Day of week
            (now.day - 1) / 30  # Day of month
        ])
        
        # Pad or truncate to fixed size
        target_size = 50
        if len(features) < target_size:
            features.extend([0.0] * (target_size - len(features)))
        elif len(features) > target_size:
            features = features[:target_size]
        
        return features
    
    def _normalize_intuition(self, intuition: Dict[str, float]) -> Dict[str, float]:
        """Normalize intuition values to 0-1 range"""
        normalized = {}
        
        for key, value in intuition.items():
            if key == 'direction':
                normalized[key] = value  # Keep as string
            else:
                normalized[key] = max(0.0, min(1.0, value))
        
        return normalized
    
    def _get_default_intuition(self) -> Dict[str, float]:
        """Return default intuition when generation fails"""
        return {
            'strength': 0.5,
            'direction': 'neutral',
            'confidence': 0.5,
            'urgency': 0.3,
            'pattern_match': 0.5,
            'market_feel': 0.5,
            'risk_sense': 0.5,
            'opportunity_sense': 0.5,
            'timing_sense': 0.5,
            'overall_gut': 0.5
        }
    
    async def learn_from_outcome(self, experience: Dict[str, Any]):
        """Learn from trading experience to improve intuition"""
        try:
            # Store experience in buffer
            self.experience_buffer.append({
                'timestamp': datetime.now(),
                'context': experience.get('context', {}),
                'outcome': experience.get('success', False),
                'profit_loss': experience.get('profit_loss', 0),
                'confidence': experience.get('confidence', 0.5)
            })
            
            # Train network if we have enough experiences
            if len(self.experience_buffer) >= 10:
                await self._train_network()
                
                # Limit buffer size
                if len(self.experience_buffer) > 1000:
                    self.experience_buffer = self.experience_buffer[-500:]
            
        except Exception as e:
            logger.error(f"❌ Error learning from outcome: {e}")
    
    async def _train_network(self):
        """Train neural network on recent experiences"""
        try:
            if len(self.experience_buffer) < 5:
                return
            
            # Prepare training data
            recent_experiences = self.experience_buffer[-50:]  # Last 50 experiences
            
            X = []
            y = []
            
            for exp in recent_experiences:
                # Prepare features
                features = self._prepare_features(exp['context'])
                X.append(features)
                
                # Prepare target (success probability)
                success = 1.0 if exp['outcome'] else 0.0
                profit_loss = max(min(exp['profit_loss'], 1.0), -1.0)  # Clamp between -1 and 1
                
                # Create target vector
                target = [
                    abs(success - 0.5) * 2,  # Strength
                    success,  # Direction (bullish/bearish)
                    exp['confidence'],  # Confidence
                    abs(profit_loss),  # Urgency
                    0.5,  # Pattern match (placeholder)
                    0.5,  # Market feel (placeholder)
                    0.5,  # Risk sense (placeholder)
                    abs(profit_loss),  # Opportunity sense
                    0.5,  # Timing sense (placeholder)
                    success  # Overall gut
                ]
                
                y.append(target)
            
            # Convert to tensors
            X_tensor = torch.FloatTensor(X)
            y_tensor = torch.FloatTensor(y)
            
            # Train for a few epochs
            self.neural_network.train()
            for epoch in range(10):
                self.optimizer.zero_grad()
                output = self.neural_network(X_tensor)
                loss = self.criterion(output, y_tensor)
                loss.backward()
                self.optimizer.step()
            
            self.neural_network.eval()
            
        except Exception as e:
            logger.error(f"❌ Error training network: {e}")
    
    async def _load_pretrained_weights(self):
        """Load pre-trained model weights"""
        # Placeholder for loading pre-trained weights
        pass
    
    def get_intuition_stats(self) -> Dict[str, Any]:
        """Get statistics about intuition network"""
        return {
            'experience_count': len(self.experience_buffer),
            'is_initialized': self.is_initialized,
            'learning_rate': self.learning_rate,
            'recent_experiences': len([e for e in self.experience_buffer 
                                     if datetime.now() - e['timestamp'] < timedelta(days=7)])
        }
