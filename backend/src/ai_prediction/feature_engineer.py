"""
Feature Engineering for Flash Loan Arbitrage
Creates and transforms features for ML models
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class FeatureEngineer:
    """
    Feature engineering for arbitrage opportunity detection
    """
    
    def __init__(self):
        self.feature_cache = {}
        self.feature_importance = {}
        self.scaling_params = {}
        
    def engineer_features(self, market_data: Dict[str, Any]) -> Dict[str, float]:
        """
        Engineer features from raw market data
        
        Args:
            market_data: Raw market data
            
        Returns:
            Engineered features dictionary
        """
        try:
            features = {}
            
            # Price-based features
            if 'prices' in market_data:
                features.update(self._extract_price_features(market_data['prices']))
            
            # Volume-based features
            if 'volumes' in market_data:
                features.update(self._extract_volume_features(market_data['volumes']))
            
            # Liquidity features
            if 'liquidity' in market_data:
                features.update(self._extract_liquidity_features(market_data['liquidity']))
            
            # Time-based features
            features.update(self._extract_temporal_features())
            
            # Market microstructure features
            features.update(self._extract_microstructure_features(market_data))
            
            # Cross-exchange features
            if 'exchanges' in market_data:
                features.update(self._extract_cross_exchange_features(market_data['exchanges']))
            
            # Technical indicators
            features.update(self._calculate_technical_indicators(market_data))
            
            # Normalize features
            features = self._normalize_features(features)
            
            # Cache features
            self.feature_cache[datetime.now().isoformat()] = features
            
            return features
            
        except Exception as e:
            logger.error(f"Error engineering features: {e}")
            return self._get_default_features()
    
    def _extract_price_features(self, prices: Dict) -> Dict[str, float]:
        """Extract price-based features"""
        features = {}
        
        if not prices:
            return features
        
        price_values = list(prices.values()) if isinstance(prices, dict) else prices
        
        if price_values:
            features['price_mean'] = np.mean(price_values)
            features['price_std'] = np.std(price_values)
            features['price_min'] = np.min(price_values)
            features['price_max'] = np.max(price_values)
            features['price_range'] = features['price_max'] - features['price_min']
            features['price_spread_pct'] = (features['price_range'] / features['price_mean']) * 100 if features['price_mean'] > 0 else 0
            
            # Price momentum
            if len(price_values) > 1:
                features['price_momentum'] = (price_values[-1] - price_values[0]) / price_values[0] if price_values[0] > 0 else 0
            
        return features
    
    def _extract_volume_features(self, volumes: Dict) -> Dict[str, float]:
        """Extract volume-based features"""
        features = {}
        
        if not volumes:
            return features
        
        volume_values = list(volumes.values()) if isinstance(volumes, dict) else volumes
        
        if volume_values:
            features['volume_total'] = np.sum(volume_values)
            features['volume_mean'] = np.mean(volume_values)
            features['volume_std'] = np.std(volume_values)
            features['volume_cv'] = features['volume_std'] / features['volume_mean'] if features['volume_mean'] > 0 else 0
            
            # Volume concentration
            if features['volume_total'] > 0:
                volume_shares = [v / features['volume_total'] for v in volume_values]
                features['volume_herfindahl'] = sum([s**2 for s in volume_shares])
            
        return features
    
    def _extract_liquidity_features(self, liquidity: Dict) -> Dict[str, float]:
        """Extract liquidity-based features"""
        features = {}
        
        if not liquidity:
            return features
        
        liquidity_values = list(liquidity.values()) if isinstance(liquidity, dict) else liquidity
        
        if liquidity_values:
            features['liquidity_total'] = np.sum(liquidity_values)
            features['liquidity_mean'] = np.mean(liquidity_values)
            features['liquidity_min'] = np.min(liquidity_values)
            features['liquidity_imbalance'] = np.std(liquidity_values) / np.mean(liquidity_values) if np.mean(liquidity_values) > 0 else 0
            
            # Liquidity depth score
            features['liquidity_depth_score'] = np.log1p(features['liquidity_total'])
            
        return features
    
    def _extract_temporal_features(self) -> Dict[str, float]:
        """Extract time-based features"""
        now = datetime.now()
        
        features = {
            'hour_of_day': now.hour,
            'day_of_week': now.weekday(),
            'minute_of_hour': now.minute,
            'is_weekend': 1 if now.weekday() >= 5 else 0,
            'is_us_market_hours': 1 if 14 <= now.hour <= 21 else 0,  # UTC
            'is_asia_market_hours': 1 if 0 <= now.hour <= 8 else 0,
            'is_europe_market_hours': 1 if 7 <= now.hour <= 16 else 0,
        }
        
        # Cyclical encoding for hour
        features['hour_sin'] = np.sin(2 * np.pi * now.hour / 24)
        features['hour_cos'] = np.cos(2 * np.pi * now.hour / 24)
        
        # Cyclical encoding for day of week
        features['day_sin'] = np.sin(2 * np.pi * now.weekday() / 7)
        features['day_cos'] = np.cos(2 * np.pi * now.weekday() / 7)
        
        return features
    
    def _extract_microstructure_features(self, market_data: Dict) -> Dict[str, float]:
        """Extract market microstructure features"""
        features = {}
        
        # Bid-ask spread features
        if 'bid' in market_data and 'ask' in market_data:
            spread = market_data['ask'] - market_data['bid']
            mid_price = (market_data['ask'] + market_data['bid']) / 2
            
            features['spread_absolute'] = spread
            features['spread_relative'] = spread / mid_price if mid_price > 0 else 0
            features['spread_bps'] = features['spread_relative'] * 10000
        
        # Order book imbalance
        if 'bid_volume' in market_data and 'ask_volume' in market_data:
            total_volume = market_data['bid_volume'] + market_data['ask_volume']
            if total_volume > 0:
                features['order_imbalance'] = (market_data['bid_volume'] - market_data['ask_volume']) / total_volume
            else:
                features['order_imbalance'] = 0
        
        # Market depth
        if 'depth' in market_data:
            features['market_depth'] = np.log1p(market_data['depth'])
        
        return features
    
    def _extract_cross_exchange_features(self, exchanges: List[Dict]) -> Dict[str, float]:
        """Extract cross-exchange arbitrage features"""
        features = {}
        
        if len(exchanges) < 2:
            return features
        
        # Price dispersion across exchanges
        prices = [ex.get('price', 0) for ex in exchanges if 'price' in ex]
        if prices:
            features['price_dispersion'] = np.std(prices) / np.mean(prices) if np.mean(prices) > 0 else 0
            features['max_price_diff'] = np.max(prices) - np.min(prices)
            features['max_price_diff_pct'] = features['max_price_diff'] / np.min(prices) * 100 if np.min(prices) > 0 else 0
        
        # Volume distribution
        volumes = [ex.get('volume', 0) for ex in exchanges if 'volume' in ex]
        if volumes:
            features['volume_concentration'] = np.max(volumes) / np.sum(volumes) if np.sum(volumes) > 0 else 0
        
        # Number of active exchanges
        features['num_active_exchanges'] = len([ex for ex in exchanges if ex.get('is_active', True)])
        
        return features
    
    def _calculate_technical_indicators(self, market_data: Dict) -> Dict[str, float]:
        """Calculate technical indicators"""
        features = {}
        
        # RSI-like indicator
        if 'price_changes' in market_data:
            gains = [c for c in market_data['price_changes'] if c > 0]
            losses = [-c for c in market_data['price_changes'] if c < 0]
            
            if gains and losses:
                avg_gain = np.mean(gains)
                avg_loss = np.mean(losses)
                if avg_loss > 0:
                    rs = avg_gain / avg_loss
                    features['rsi'] = 100 - (100 / (1 + rs))
                else:
                    features['rsi'] = 100
            else:
                features['rsi'] = 50
        
        # Volatility
        if 'prices' in market_data:
            prices = list(market_data['prices'].values()) if isinstance(market_data['prices'], dict) else market_data['prices']
            if len(prices) > 1:
                returns = np.diff(prices) / prices[:-1]
                features['volatility'] = np.std(returns) * np.sqrt(252)  # Annualized
        
        # Moving average convergence
        if 'ma_short' in market_data and 'ma_long' in market_data:
            features['macd'] = market_data['ma_short'] - market_data['ma_long']
            features['macd_signal'] = features['macd'] / market_data['ma_long'] if market_data['ma_long'] > 0 else 0
        
        return features
    
    def _normalize_features(self, features: Dict[str, float]) -> Dict[str, float]:
        """Normalize features to [0, 1] range"""
        normalized = {}
        
        for key, value in features.items():
            if key not in self.scaling_params:
                # Initialize scaling parameters
                self.scaling_params[key] = {
                    'min': value,
                    'max': value
                }
            else:
                # Update scaling parameters
                self.scaling_params[key]['min'] = min(self.scaling_params[key]['min'], value)
                self.scaling_params[key]['max'] = max(self.scaling_params[key]['max'], value)
            
            # Normalize
            min_val = self.scaling_params[key]['min']
            max_val = self.scaling_params[key]['max']
            
            if max_val > min_val:
                normalized[key] = (value - min_val) / (max_val - min_val)
            else:
                normalized[key] = 0.5  # Default to middle if no range
        
        return normalized
    
    def _get_default_features(self) -> Dict[str, float]:
        """Get default feature values"""
        return {
            'price_mean': 0,
            'price_std': 0,
            'volume_total': 0,
            'liquidity_total': 0,
            'hour_of_day': datetime.now().hour,
            'day_of_week': datetime.now().weekday(),
            'spread_relative': 0,
            'order_imbalance': 0,
            'volatility': 0.2,  # Default 20% volatility
            'rsi': 50,  # Neutral RSI
        }
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance scores"""
        # Simulated feature importance (would be from trained model)
        return {
            'max_price_diff_pct': 0.25,
            'liquidity_total': 0.20,
            'volume_total': 0.15,
            'spread_relative': 0.10,
            'volatility': 0.08,
            'order_imbalance': 0.07,
            'hour_of_day': 0.05,
            'price_dispersion': 0.05,
            'rsi': 0.03,
            'day_of_week': 0.02
        }
    
    def select_top_features(self, features: Dict[str, float], n: int = 10) -> Dict[str, float]:
        """Select top N most important features"""
        importance = self.get_feature_importance()
        
        # Get features that exist and have importance scores
        available_features = {
            k: features[k] 
            for k in features 
            if k in importance
        }
        
        # Sort by importance and select top N
        sorted_features = sorted(
            available_features.items(),
            key=lambda x: importance.get(x[0], 0),
            reverse=True
        )[:n]
        
        return dict(sorted_features)
