"""Pattern Recognition Module for Consciousness Engine"""

import numpy as np
from typing import List, Tuple, Optional, Dict, Any
import torch
import torch.nn as nn
import torch.nn.functional as F
import logging

logger = logging.getLogger(__name__)


class PatternRecognition(nn.Module):
    """Neural network for recognizing patterns in consciousness data."""
    
    def __init__(self, input_dim: int = 256, hidden_dim: int = 128, num_patterns: int = 16):
        super().__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.num_patterns = num_patterns
        
        # Convolutional layers for pattern detection
        self.conv1 = nn.Conv1d(1, 32, kernel_size=3, padding=1)
        self.conv2 = nn.Conv1d(32, 64, kernel_size=3, padding=1)
        self.pool = nn.MaxPool1d(2)
        
        # Fully connected layers
        self.fc1 = nn.Linear(64 * (input_dim // 2), hidden_dim)
        self.fc2 = nn.Linear(hidden_dim, hidden_dim // 2)
        self.fc3 = nn.Linear(hidden_dim // 2, num_patterns)
        
        # Activation functions
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.4)
        
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass through the pattern recognition network."""
        # Add channel dimension for conv1d
        x = x.unsqueeze(1)
        
        # Convolutional layers
        x = self.relu(self.conv1(x))
        x = self.pool(x)
        x = self.relu(self.conv2(x))
        x = self.pool(x)
        
        # Flatten for fully connected layers
        x = x.view(x.size(0), -1)
        
        # Fully connected layers
        x = self.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.relu(self.fc2(x))
        x = self.dropout(x)
        x = self.fc3(x)
        
        return F.softmax(x, dim=1)
    
    async def initialize(self):
        """Initialize the pattern recognition system"""
        # Initialize any required resources
        self.eval()
        return self

    def detect_trend(self, price_array: np.ndarray) -> Optional[Dict[str, Any]]:
        """Detect trend in price data"""
        if price_array is None or len(price_array) < 3:
            return None
            
        # Ensure we have numeric values
        try:
            # Handle both dict and numeric values
            numeric_values = []
            for x in price_array:
                if isinstance(x, dict):
                    # Extract numeric value from dict
                    if 'value' in x:
                        numeric_values.append(float(x['value']))
                    elif 'price' in x:
                        numeric_values.append(float(x['price']))
                    else:
                        # Try to find any numeric value in dict
                        for val in x.values():
                            if isinstance(val, (int, float)):
                                numeric_values.append(float(val))
                                break
                        else:
                            numeric_values.append(0.0)
                elif isinstance(x, (int, float, str)):
                    numeric_values.append(float(x))
                else:
                    numeric_values.append(0.0)
                    
            if len(numeric_values) < 3:
                return None
                
            price_array = np.array(numeric_values)
            slope = np.polyfit(range(len(price_array)), price_array, 1)[0]
            
            if abs(slope) < 0.001:
                return None
                
            trend_type = "uptrend" if slope > 0 else "downtrend"
            strength = min(1.0, abs(slope) * 100)
            
            return {
                "type": "trend",
                "subtype": trend_type,
                "strength": float(strength),
                "confidence": min(1.0, strength * 0.8)
            }
        except (ValueError, TypeError, KeyError):
            return None

    async def analyze_patterns(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze patterns in market data"""
        try:
            prices = data.get('prices', [])
            volumes = data.get('volumes', [])
            indicators = data.get('indicators', {})
            
            if prices is None or len(prices) == 0:
                return {'patterns': [], 'confidence': 0.0}
            
            # Convert to numeric arrays safely
            def safe_convert_to_numeric(values):
                """Safely convert mixed types to numeric array"""
                if not values:
                    return np.array([])
                
                numeric_values = []
                for val in values:
                    if isinstance(val, dict):
                        # Handle dict values
                        if 'value' in val:
                            numeric_values.append(float(val['value']))
                        elif 'price' in val:
                            numeric_values.append(float(val['price']))
                        elif 'volume' in val:
                            numeric_values.append(float(val['volume']))
                        else:
                            # Try to find any numeric value
                            for v in val.values():
                                if isinstance(v, (int, float)):
                                    numeric_values.append(float(v))
                                    break
                            else:
                                numeric_values.append(0.0)
                    elif isinstance(val, (int, float, str)):
                        try:
                            numeric_values.append(float(val))
                        except (ValueError, TypeError):
                            numeric_values.append(0.0)
                    else:
                        numeric_values.append(0.0)
                
                return np.array(numeric_values)
            
            price_array = safe_convert_to_numeric(prices)
            volume_array = safe_convert_to_numeric(volumes)
            
            if len(price_array) < 3:
                return {'patterns': [], 'confidence': 0.0}
            
            # Detect patterns
            patterns = []
            
            # Price patterns
            if len(price_array) >= 3:
                recent_trend = self.detect_trend(price_array[-min(10, len(price_array)):])
                if recent_trend:
                    patterns.append(recent_trend)
                
                support_resistance = self._detect_support_resistance(price_array)
                if support_resistance:
                    patterns.append(support_resistance)
            
            # Volume patterns
            if len(volume_array) >= 3:
                volume_pattern = self._detect_volume_pattern(volume_array)
                if volume_pattern:
                    patterns.append(volume_pattern)
            
            # Technical indicator patterns
            indicator_patterns = self._detect_indicator_patterns(indicators)
            patterns.extend(indicator_patterns)
            
            return {
                'patterns': patterns,
                'primary_pattern': patterns[0] if patterns else None,
                'confidence': min(1.0, len(patterns) * 0.2),
                'strength': self._calculate_pattern_strength(patterns),
                'clarity': self._calculate_pattern_clarity(patterns)
            }
            
        except Exception as e:
            logger.error(f"❌ Error analyzing patterns: {e}")
            return {'patterns': [], 'confidence': 0.0}

    def detect_patterns(self, data: np.ndarray) -> Dict[str, float]:
        """Detect patterns in input data and return confidence scores."""
        self.eval()
        with torch.no_grad():
            tensor_data = torch.FloatTensor(data).unsqueeze(0)
            predictions = self.forward(tensor_data)
            patterns = [f'pattern_{i}' for i in range(self.num_patterns)]
            return dict(zip(patterns, predictions[0].numpy()))

    async def _detect_trend_async(self, price_array: np.ndarray) -> Optional[Dict[str, Any]]:
        """Async version of trend detection."""
        if len(price_array) < 3:
            return None
            
        slope = np.polyfit(range(len(price_array)), price_array, 1)[0]
        
        if abs(slope) < 0.001:
            return None
            
        trend_type = "uptrend" if slope > 0 else "downtrend"
        strength = min(1.0, abs(slope) * 100)
        
        return {
            "type": "trend",
            "subtype": trend_type,
            "strength": float(strength),
            "confidence": min(1.0, strength * 0.8)
        }

    def _detect_support_resistance(self, price_array: np.ndarray) -> Optional[Dict[str, Any]]:
        """Detect support and resistance levels."""
        if price_array is None or len(price_array) < 5:
            return None
            
        try:
            # Ensure all values are numeric
            numeric_values = []
            for val in price_array:
                if isinstance(val, dict):
                    # Extract numeric value from dict
                    if 'value' in val:
                        numeric_values.append(float(val['value']))
                    elif 'price' in val:
                        numeric_values.append(float(val['price']))
                    else:
                        # Find any numeric value
                        for v in val.values():
                            if isinstance(v, (int, float)):
                                numeric_values.append(float(v))
                                break
                        else:
                            numeric_values.append(0.0)
                elif isinstance(val, (int, float, str)):
                    numeric_values.append(float(val))
                else:
                    numeric_values.append(0.0)
            
            price_array = np.array(numeric_values)
            if len(price_array) < 5:
                return None
                
            max_price = np.max(price_array)
            min_price = np.min(price_array)
            range_size = max_price - min_price
            
            if range_size == 0:
                return None
                
            current_price = price_array[-1]
            resistance_level = max_price * 0.95
            support_level = min_price * 1.05
            
            if current_price >= resistance_level:
                return {
                    "type": "resistance",
                    "level": float(resistance_level),
                    "confidence": 0.7
                }
            elif current_price <= support_level:
                return {
                    "type": "support", 
                    "level": float(support_level),
                    "confidence": 0.7
                }
                
            return None
        except (ValueError, TypeError):
            return None

    def _detect_volume_pattern(self, volume_array: np.ndarray) -> Optional[Dict[str, Any]]:
        """Detect volume patterns."""
        if len(volume_array) < 3:
            return None
            
        avg_volume = np.mean(volume_array)
        current_volume = volume_array[-1]
        
        if avg_volume == 0:
            return None
            
        volume_ratio = current_volume / avg_volume
        
        if volume_ratio > 1.5:
            return {
                "type": "volume_spike",
                "ratio": float(volume_ratio),
                "confidence": min(1.0, (volume_ratio - 1) * 0.5)
            }
            
        return None

    def _detect_indicator_patterns(self, indicators: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect patterns in technical indicators."""
        patterns = []
        
        # RSI patterns
        rsi = indicators.get('rsi')
        if rsi is not None:
            if rsi > 70:
                patterns.append({
                    "type": "indicator",
                    "subtype": "rsi_overbought",
                    "value": float(rsi),
                    "confidence": min(1.0, (rsi - 70) / 30)
                })
            elif rsi < 30:
                patterns.append({
                    "type": "indicator",
                    "subtype": "rsi_oversold",
                    "value": float(rsi),
                    "confidence": min(1.0, (30 - rsi) / 30)
                })

        return patterns

    def _calculate_pattern_strength(self, patterns: List[Dict[str, Any]]) -> float:
        """Calculate overall pattern strength."""
        if not patterns:
            return 0.0
        return np.mean([p.get('strength', p.get('confidence', 0.5)) for p in patterns])

    def _calculate_pattern_clarity(self, patterns: List[Dict[str, Any]]) -> float:
        """Calculate pattern clarity score."""
        if not patterns:
            return 0.0
        return min(1.0, len(patterns) * 0.3)
