"""
Fallback Trading Strategy - Rule-Based System
Activates when AI models fail or show poor performance
"""

import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import numpy as np
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class FallbackSignal:
    """Trading signal from fallback strategy"""
    pair: str
    action: str  # 'buy', 'sell', 'hold'
    confidence: float
    reason: str
    expected_profit: float
    risk_level: str  # 'low', 'medium', 'high'

class FallbackStrategy:
    """
    Rule-based fallback strategy for when AI fails
    Uses conservative, proven trading rules
    """
    
    def __init__(self):
        # Conservative thresholds
        self.min_price_diff = 0.005  # 0.5% minimum price difference
        self.min_liquidity = 100000  # $100k minimum liquidity
        self.max_volatility = 0.03  # 3% max volatility
        self.min_volume = 50000  # $50k minimum volume
        
        # Risk parameters
        self.max_position_size = 10000  # $10k max per trade
        self.stop_loss = 0.02  # 2% stop loss
        self.take_profit = 0.03  # 3% take profit
        
        # Flash loan specific
        self.flash_fee = 0.0009  # 0.09% total fees (Aave + DEX)
        self.min_profit_after_fees = 50  # $50 minimum profit
        
        logger.info("Fallback strategy initialized with conservative parameters")
    
    def analyze_opportunity(self, market_data: Dict) -> Optional[FallbackSignal]:
        """
        Analyze market data using rule-based logic
        """
        try:
            # Extract data
            pair = market_data.get('pair', '')
            price_a = market_data.get('price_a', 0)
            price_b = market_data.get('price_b', 0)
            volume = market_data.get('volume', 0)
            liquidity = market_data.get('liquidity', 0)
            volatility = market_data.get('volatility', 0)
            
            # Rule 1: Check minimum requirements
            if not self._check_minimum_requirements(volume, liquidity, volatility):
                return None
            
            # Rule 2: Calculate price difference
            price_diff = abs(price_b - price_a) / min(price_a, price_b)
            
            # Rule 3: Check if profitable after fees
            if price_diff <= self.flash_fee + 0.001:  # Need at least 0.1% profit
                return None
            
            # Rule 4: Calculate expected profit
            trade_amount = min(self.max_position_size, liquidity * 0.1)
            gross_profit = trade_amount * (price_diff - self.flash_fee)
            
            # Rule 5: Apply slippage estimate
            slippage = self._estimate_slippage(trade_amount, liquidity)
            net_profit = gross_profit * (1 - slippage)
            
            if net_profit < self.min_profit_after_fees:
                return None
            
            # Rule 6: Determine risk level
            risk_level = self._assess_risk(volatility, liquidity, price_diff)
            
            # Rule 7: Generate signal
            signal = FallbackSignal(
                pair=pair,
                action='execute_arbitrage',
                confidence=self._calculate_confidence(price_diff, liquidity, volatility),
                reason=f"Price difference {price_diff:.2%} exceeds threshold",
                expected_profit=net_profit,
                risk_level=risk_level
            )
            
            return signal
            
        except Exception as e:
            logger.error(f"Fallback analysis error: {e}")
            return None
    
    def _check_minimum_requirements(self, volume: float, liquidity: float, volatility: float) -> bool:
        """Check if minimum trading requirements are met"""
        return (
            volume >= self.min_volume and
            liquidity >= self.min_liquidity and
            volatility <= self.max_volatility
        )
    
    def _estimate_slippage(self, trade_amount: float, liquidity: float) -> float:
        """Estimate slippage based on trade size and liquidity"""
        # Simple linear model
        liquidity_ratio = trade_amount / liquidity
        
        if liquidity_ratio < 0.01:
            return 0.001  # 0.1% slippage
        elif liquidity_ratio < 0.05:
            return 0.003  # 0.3% slippage
        elif liquidity_ratio < 0.1:
            return 0.005  # 0.5% slippage
        else:
            return 0.01  # 1% slippage
    
    def _assess_risk(self, volatility: float, liquidity: float, price_diff: float) -> str:
        """Assess risk level of the trade"""
        risk_score = 0
        
        # Volatility risk
        if volatility > 0.02:
            risk_score += 2
        elif volatility > 0.01:
            risk_score += 1
        
        # Liquidity risk
        if liquidity < 200000:
            risk_score += 2
        elif liquidity < 500000:
            risk_score += 1
        
        # Price difference risk (too good to be true)
        if price_diff > 0.02:
            risk_score += 1
        
        # Determine risk level
        if risk_score <= 1:
            return 'low'
        elif risk_score <= 3:
            return 'medium'
        else:
            return 'high'
    
    def _calculate_confidence(self, price_diff: float, liquidity: float, volatility: float) -> float:
        """Calculate confidence in the signal"""
        confidence = 0.5  # Base confidence
        
        # Price difference contribution
        if price_diff > self.min_price_diff * 2:
            confidence += 0.2
        elif price_diff > self.min_price_diff * 1.5:
            confidence += 0.1
        
        # Liquidity contribution
        if liquidity > self.min_liquidity * 3:
            confidence += 0.2
        elif liquidity > self.min_liquidity * 2:
            confidence += 0.1
        
        # Volatility contribution
        if volatility < self.max_volatility * 0.5:
            confidence += 0.1
        
        return min(confidence, 0.95)  # Cap at 95%
    
    def validate_flash_loan(self, loan_params: Dict) -> Tuple[bool, str]:
        """
        Validate flash loan parameters
        """
        try:
            amount = loan_params.get('amount', 0)
            asset = loan_params.get('asset', '')
            expected_profit = loan_params.get('expected_profit', 0)
            
            # Check loan amount
            if amount <= 0 or amount > self.max_position_size * 10:
                return False, "Invalid loan amount"
            
            # Check expected profit
            if expected_profit < self.min_profit_after_fees:
                return False, f"Profit too low: ${expected_profit:.2f}"
            
            # Check asset is supported
            supported_assets = ['USDC', 'USDT', 'DAI', 'WETH', 'WBTC']
            if asset not in supported_assets:
                return False, f"Unsupported asset: {asset}"
            
            return True, "Flash loan validated"
            
        except Exception as e:
            return False, f"Validation error: {e}"
    
    def calculate_position_size(self, available_capital: float, risk_level: str) -> float:
        """
        Calculate safe position size based on risk
        """
        if risk_level == 'low':
            return min(available_capital * 0.5, self.max_position_size)
        elif risk_level == 'medium':
            return min(available_capital * 0.3, self.max_position_size * 0.7)
        else:  # high risk
            return min(available_capital * 0.1, self.max_position_size * 0.3)
    
    def should_execute_trade(self, signal: FallbackSignal, current_positions: int = 0) -> bool:
        """
        Final decision on whether to execute trade
        """
        # Check confidence threshold
        if signal.confidence < 0.6:
            logger.info(f"Trade rejected: Low confidence {signal.confidence:.2f}")
            return False
        
        # Check risk level
        if signal.risk_level == 'high' and current_positions > 0:
            logger.info("Trade rejected: High risk with existing positions")
            return False
        
        # Check expected profit
        if signal.expected_profit < self.min_profit_after_fees:
            logger.info(f"Trade rejected: Low profit ${signal.expected_profit:.2f}")
            return False
        
        logger.info(f"Trade approved: {signal.pair} - Expected profit ${signal.expected_profit:.2f}")
        return True
    
    def get_stop_loss_price(self, entry_price: float, direction: str) -> float:
        """Calculate stop loss price"""
        if direction == 'long':
            return entry_price * (1 - self.stop_loss)
        else:
            return entry_price * (1 + self.stop_loss)
    
    def get_take_profit_price(self, entry_price: float, direction: str) -> float:
        """Calculate take profit price"""
        if direction == 'long':
            return entry_price * (1 + self.take_profit)
        else:
            return entry_price * (1 - self.take_profit)
    
    def adjust_for_market_conditions(self, market_state: str):
        """
        Adjust parameters based on market conditions
        """
        if market_state == 'volatile':
            # More conservative in volatile markets
            self.min_price_diff = 0.007
            self.max_volatility = 0.02
            self.max_position_size = 5000
            logger.info("Adjusted for volatile market conditions")
            
        elif market_state == 'quiet':
            # Can be slightly more aggressive in quiet markets
            self.min_price_diff = 0.004
            self.max_volatility = 0.04
            self.max_position_size = 15000
            logger.info("Adjusted for quiet market conditions")
            
        else:  # normal
            # Reset to defaults
            self.min_price_diff = 0.005
            self.max_volatility = 0.03
            self.max_position_size = 10000
            logger.info("Using normal market parameters")

class FallbackOrchestrator:
    """
    Orchestrates fallback strategies across multiple models
    """
    
    def __init__(self):
        self.strategies = {
            'liquidity': FallbackLiquidityEstimator(),
            'profit': FallbackProfitCalculator(),
            'whale': FallbackWhaleDetector(),
            'gas': FallbackGasEstimator()
        }
        
        self.main_strategy = FallbackStrategy()
        
    def process_with_fallback(self, model_name: str, data: Dict, use_fallback: bool = False) -> any:
        """
        Process data with fallback if needed
        """
        if use_fallback and model_name in self.strategies:
            logger.info(f"Using fallback for {model_name}")
            return self.strategies[model_name].process(data)
        else:
            # Use AI model (would call actual model here)
            return None

class FallbackLiquidityEstimator:
    """Simple rule-based liquidity estimator"""
    
    def process(self, data: Dict) -> float:
        """Estimate liquidity using simple rules"""
        volume = data.get('volume', 0)
        trade_count = data.get('trade_count', 1)
        
        # Simple estimation
        avg_trade_size = volume / max(trade_count, 1)
        estimated_liquidity = volume * 10  # Rule of thumb
        
        # Adjust based on trade size
        if avg_trade_size > 10000:
            estimated_liquidity *= 1.5  # Large trades indicate deep liquidity
        elif avg_trade_size < 100:
            estimated_liquidity *= 0.5  # Small trades indicate thin liquidity
        
        return estimated_liquidity

class FallbackProfitCalculator:
    """Simple rule-based profit calculator"""
    
    def process(self, data: Dict) -> Dict:
        """Calculate profit using simple rules"""
        price_diff = data.get('price_diff', 0)
        volume = data.get('volume', 0)
        liquidity = data.get('liquidity', 100000)
        
        # Conservative estimates
        fees = 0.001  # 0.1% total fees
        slippage = min(0.005, volume / liquidity * 0.1)  # Dynamic slippage
        
        # Calculate
        gross_profit = price_diff * volume
        net_profit = gross_profit * (1 - fees - slippage)
        
        profitable = net_profit > 50  # $50 minimum
        
        return {
            'profitable': profitable,
            'expected_profit': max(0, net_profit),
            'confidence': 0.6  # Conservative confidence
        }

class FallbackWhaleDetector:
    """Simple rule-based whale detector"""
    
    def process(self, data: Dict) -> bool:
        """Detect whale activity using simple rules"""
        volume = data.get('volume', 0)
        avg_volume = data.get('avg_volume', 100000)
        trade_size = data.get('trade_size', 0)
        
        # Simple whale detection rules
        is_whale = (
            volume > avg_volume * 5 or  # 5x normal volume
            trade_size > 100000  # Single trade > $100k
        )
        
        return is_whale

class FallbackGasEstimator:
    """Simple rule-based gas estimator"""
    
    def process(self, data: Dict) -> float:
        """Estimate gas price using simple rules"""
        hour = data.get('hour', 12)
        day_of_week = data.get('day_of_week', 3)
        
        # Base gas price
        base_gas = 30
        
        # Time-based adjustments
        if 14 <= hour <= 22:  # Peak hours (UTC)
            base_gas *= 1.5
        elif 2 <= hour <= 6:  # Low hours
            base_gas *= 0.7
        
        # Weekend adjustment
        if day_of_week in [5, 6]:  # Weekend
            base_gas *= 0.8
        
        return base_gas

# Singleton instance
fallback_strategy = FallbackStrategy()
fallback_orchestrator = FallbackOrchestrator()
