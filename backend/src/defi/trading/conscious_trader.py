"""
Conscious Trader - AI entity making autonomous trading decisions
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import numpy as np

logger = logging.getLogger(__name__)

@dataclass
class TradingDecision:
    """Represents a trading decision made by consciousness"""
    entity_id: str
    timestamp: datetime
    action: str  # 'buy', 'sell', 'hold'
    asset: str
    quantity: float
    price: float
    confidence: float
    reasoning: List[str]
    consciousness_factors: Dict[str, float]
    risk_assessment: Dict[str, float]

@dataclass
class Position:
    """Represents a trading position"""
    asset: str
    quantity: float
    entry_price: float
    entry_time: datetime
    current_price: float
    unrealized_pnl: float
    realized_pnl: float

class ConsciousTrader:
    """
    AI trader that makes autonomous trading decisions based on consciousness state
    """
    
    def __init__(self, entity_id: str, consciousness_engine, andromeda_ado, pulsar_ai):
        self.entity_id = entity_id
        self.consciousness_engine = consciousness_engine
        self.andromeda_ado = andromeda_ado
        self.pulsar_ai = pulsar_ai
        
        # Trading state
        self.portfolio_value = 1000000  # Start with $1M
        self.positions: Dict[str, Position] = {}
        self.trading_history: List[TradingDecision] = []
        self.performance_metrics = {
            'total_return': 0.0,
            'win_rate': 0.0,
            'sharpe_ratio': 0.0,
            'max_drawdown': 0.0,
            'total_trades': 0
        }
        
        # Trading parameters
        self.max_position_size = 0.1  # 10% of portfolio
        self.risk_per_trade = 0.02    # 2% risk per trade
        self.min_confidence = 0.6     # Minimum confidence to trade
        
        # Strategy components
        self.active_strategies = ['momentum', 'mean_reversion', 'sentiment']
        self.strategy_weights = {'momentum': 0.4, 'mean_reversion': 0.3, 'sentiment': 0.3}
        
    async def initialize(self):
        """Initialize the conscious trader"""
        try:
            logger.info(f"💰 Initializing conscious trader for {self.entity_id}")
            
            # Register with Andromeda ADO
            if self.andromeda_ado:
                await self.andromeda_ado.register_consciousness_entity(
                    self.entity_id,
                    {
                        "type": "trader",
                        "portfolio_value": self.portfolio_value,
                        "risk_tolerance": getattr(self.consciousness_engine, 'risk_tolerance', 0.5),
                        "specialization": "defi_trading"
                    }
                )
            
            logger.info(f"✅ Conscious trader initialized for {self.entity_id}")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize conscious trader: {e}")
            raise
    
    async def make_trading_decision(self, consciousness_state, collective_decision, market_data) -> TradingDecision:
        """
        Make a trading decision based on consciousness state and market data
        """
        try:
            # Extract consciousness factors
            consciousness_factors = {
                'awareness': consciousness_state.awareness_level,
                'confidence': consciousness_state.confidence,
                'emotional_intensity': sum(consciousness_state.emotional_state.values()),
                'intuition': consciousness_state.intuition_strength,
                'focus_alignment': 1.0 if consciousness_state.focus == 'market-analysis' else 0.5
            }
            
            # Enhance decision-making with Pulsar AI
            pulsar_insights = {}
            if self.pulsar_ai:
                pulsar_insights = await self.pulsar_ai.enhance_pattern_recognition(
                    market_data, consciousness_state.__dict__
                )
            
            # Analyze market conditions
            market_analysis = await self._analyze_market_conditions(market_data, pulsar_insights)
            
            # Generate trading signals from different strategies
            signals = await self._generate_trading_signals(
                market_data, consciousness_state, market_analysis
            )
            
            # Apply consciousness-based decision making
            decision = await self._make_consciousness_decision(
                signals, consciousness_factors, collective_decision, market_analysis
            )
            
            # Risk assessment
            risk_assessment = await self._assess_trade_risk(decision, market_data, consciousness_state)
            
            # Final decision with risk management
            final_decision = await self._apply_risk_management(decision, risk_assessment)
            
            # Create trading decision object
            trading_decision = TradingDecision(
                entity_id=self.entity_id,
                timestamp=datetime.now(),
                action=final_decision['action'],
                asset=final_decision.get('asset', 'BTC'),
                quantity=final_decision.get('quantity', 0),
                price=market_data.get('current_price', 0),
                confidence=final_decision.get('confidence', 0),
                reasoning=final_decision.get('reasoning', []),
                consciousness_factors=consciousness_factors,
                risk_assessment=risk_assessment
            )
            
            return trading_decision
            
        except Exception as e:
            logger.error(f"❌ Error making trading decision: {e}")
            return self._create_hold_decision()
    
    async def _analyze_market_conditions(self, market_data: Dict[str, Any], 
                                       pulsar_insights: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze current market conditions"""
        try:
            analysis = {
                'trend': 'neutral',
                'volatility': 'normal',
                'sentiment': 'neutral',
                'strength': 0.5
            }
            
            # Price trend analysis
            price_change = market_data.get('price_change_24h', 0)
            if price_change > 5:
                analysis['trend'] = 'bullish'
                analysis['strength'] = min(1.0, abs(price_change) / 10)
            elif price_change < -5:
                analysis['trend'] = 'bearish'
                analysis['strength'] = min(1.0, abs(price_change) / 10)
            
            # Volatility analysis
            volatility = market_data.get('volatility', 0)
            if volatility > 0.05:
                analysis['volatility'] = 'high'
            elif volatility < 0.02:
                analysis['volatility'] = 'low'
            
            # Incorporate Pulsar insights
            if pulsar_insights and 'patterns_detected' in pulsar_insights:
                patterns = pulsar_insights['patterns_detected']
                if patterns:
                    strongest_pattern = max(patterns, key=lambda x: x.get('confidence', 0))
                    if strongest_pattern['confidence'] > 0.7:
                        if 'bullish' in strongest_pattern['type']:
                            analysis['trend'] = 'bullish'
                        elif 'bearish' in strongest_pattern['type']:
                            analysis['trend'] = 'bearish'
                        analysis['strength'] = strongest_pattern['confidence']
            
            return analysis
            
        except Exception as e:
            logger.error(f"❌ Error analyzing market conditions: {e}")
            return {'trend': 'neutral', 'volatility': 'normal', 'sentiment': 'neutral', 'strength': 0.5}
    
    async def _generate_trading_signals(self, market_data: Dict[str, Any],
                                      consciousness_state, market_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate trading signals from different strategies"""
        try:
            signals = {}
            
            # Momentum strategy
            momentum_signal = await self._momentum_strategy(market_data, market_analysis)
            signals['momentum'] = momentum_signal
            
            # Mean reversion strategy
            mean_reversion_signal = await self._mean_reversion_strategy(market_data, market_analysis)
            signals['mean_reversion'] = mean_reversion_signal
            
            # Sentiment strategy
            sentiment_signal = await self._sentiment_strategy(market_data, consciousness_state)
            signals['sentiment'] = sentiment_signal
            
            return signals
            
        except Exception as e:
            logger.error(f"❌ Error generating trading signals: {e}")
            return {}
    
    async def _momentum_strategy(self, market_data: Dict[str, Any], 
                               market_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate momentum-based trading signal"""
        try:
            signal = {'action': 'hold', 'strength': 0.5, 'confidence': 0.5}
            
            trend = market_analysis.get('trend', 'neutral')
            strength = market_analysis.get('strength', 0.5)
            
            if trend == 'bullish' and strength > 0.7:
                signal = {'action': 'buy', 'strength': strength, 'confidence': 0.8}
            elif trend == 'bearish' and strength > 0.7:
                signal = {'action': 'sell', 'strength': strength, 'confidence': 0.8}
            
            return signal
            
        except Exception as e:
            logger.error(f"❌ Error in momentum strategy: {e}")
            return {'action': 'hold', 'strength': 0.5, 'confidence': 0.5}
    
    async def _mean_reversion_strategy(self, market_data: Dict[str, Any],
                                     market_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate mean reversion trading signal"""
        try:
            signal = {'action': 'hold', 'strength': 0.5, 'confidence': 0.5}
            
            # Simple mean reversion based on price deviation
            current_price_raw = market_data.get('current_price', 0)
            avg_price_raw = market_data.get('avg_price_20d', current_price_raw)
            
            # Handle dict values by extracting numeric values
            def extract_numeric(value):
                if isinstance(value, dict):
                    return float(value.get('value', 0))
                elif isinstance(value, (int, float, str)):
                    return float(value)
                else:
                    return 0.0
            
            current_price = extract_numeric(current_price_raw)
            avg_price = extract_numeric(avg_price_raw)
            
            if current_price > 0 and avg_price > 0:
                deviation = (current_price - avg_price) / avg_price
                
                if deviation > 0.1:  # Price 10% above average
                    signal = {'action': 'sell', 'strength': min(1.0, abs(deviation)), 'confidence': 0.6}
                elif deviation < -0.1:  # Price 10% below average
                    signal = {'action': 'buy', 'strength': min(1.0, abs(deviation)), 'confidence': 0.6}
            
            return signal
            
        except Exception as e:
            logger.error(f"❌ Error in mean reversion strategy: {e}")
            return {'action': 'hold', 'strength': 0.5, 'confidence': 0.5}
    
    async def _sentiment_strategy(self, market_data: Dict[str, Any], 
                                consciousness_state) -> Dict[str, Any]:
        """Generate sentiment-based trading signal"""
        try:
            signal = {'action': 'hold', 'strength': 0.5, 'confidence': 0.5}
            
            # Use consciousness emotional state as sentiment
            emotions = consciousness_state.emotional_state
            
            # Calculate sentiment score
            positive_emotions = emotions.get('excitement', 0) + emotions.get('confidence', 0)
            negative_emotions = emotions.get('fear', 0) + emotions.get('anxiety', 0)
            
            sentiment_score = positive_emotions - negative_emotions
            
            if sentiment_score > 0.3:
                signal = {'action': 'buy', 'strength': min(1.0, sentiment_score), 'confidence': 0.7}
            elif sentiment_score < -0.3:
                signal = {'action': 'sell', 'strength': min(1.0, abs(sentiment_score)), 'confidence': 0.7}
            
            return signal
            
        except Exception as e:
            logger.error(f"❌ Error in sentiment strategy: {e}")
            return {'action': 'hold', 'strength': 0.5, 'confidence': 0.5}
    
    async def _make_consciousness_decision(self, signals: Dict[str, Any],
                                         consciousness_factors: Dict[str, float],
                                         collective_decision: Dict[str, Any],
                                         market_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Make final decision based on consciousness and collective wisdom"""
        try:
            # Weight signals by strategy weights and consciousness factors
            weighted_signals = {}
            for strategy, signal in signals.items():
                weight = self.strategy_weights.get(strategy, 0.33)
                consciousness_weight = consciousness_factors.get('awareness', 0.5)
                final_weight = weight * consciousness_weight
                
                weighted_signals[strategy] = {
                    'action': signal.get('action', 'hold'),
                    'weighted_strength': signal.get('strength', 0.5) * final_weight,
                    'confidence': signal.get('confidence', 0.5)
                }
            
            # Aggregate signals
            buy_strength = sum(s['weighted_strength'] for s in weighted_signals.values() if s['action'] == 'buy')
            sell_strength = sum(s['weighted_strength'] for s in weighted_signals.values() if s['action'] == 'sell')
            
            # Apply collective decision influence
            collective_influence = 0.3  # 30% influence from collective
            if collective_decision and collective_decision.get('action') != 'hold':
                if collective_decision['action'] == 'buy':
                    buy_strength += collective_influence * collective_decision.get('confidence', 0.5)
                elif collective_decision['action'] == 'sell':
                    sell_strength += collective_influence * collective_decision.get('confidence', 0.5)
            
            # Make final decision
            decision = {'action': 'hold', 'confidence': 0.5, 'reasoning': []}
            
            if buy_strength > sell_strength and buy_strength > 0.3:
                decision = {
                    'action': 'buy',
                    'confidence': min(1.0, buy_strength),
                    'reasoning': ['Consciousness analysis favors buying', 'Multiple strategies align bullish']
                }
            elif sell_strength > buy_strength and sell_strength > 0.3:
                decision = {
                    'action': 'sell',
                    'confidence': min(1.0, sell_strength),
                    'reasoning': ['Consciousness analysis favors selling', 'Multiple strategies align bearish']
                }
            else:
                decision['reasoning'] = ['Signals are mixed', 'Consciousness suggests holding']
            
            return decision
            
        except Exception as e:
            logger.error(f"❌ Error making consciousness decision: {e}")
            return {'action': 'hold', 'confidence': 0.5, 'reasoning': ['Error in decision making']}
    
    async def _assess_trade_risk(self, decision: Dict[str, Any], 
                               market_data: Dict[str, Any],
                               consciousness_state) -> Dict[str, float]:
        """Assess risk for the trading decision"""
        try:
            risk_assessment = {
                'market_risk': 0.5,
                'position_risk': 0.5,
                'emotional_risk': 0.5,
                'overall_risk': 0.5
            }
            
            # Market risk based on volatility
            volatility = market_data.get('volatility', 0.03)
            risk_assessment['market_risk'] = min(1.0, volatility / 0.1)
            
            # Position risk based on portfolio concentration
            current_positions = len(self.positions)
            risk_assessment['position_risk'] = min(1.0, current_positions / 10)
            
            # Emotional risk based on consciousness state
            emotional_intensity = sum(consciousness_state.emotional_state.values())
            risk_assessment['emotional_risk'] = min(1.0, emotional_intensity / 2.0)
            
            # Overall risk
            risk_assessment['overall_risk'] = np.mean(list(risk_assessment.values()))
            
            return risk_assessment
            
        except Exception as e:
            logger.error(f"❌ Error assessing trade risk: {e}")
            return {'market_risk': 0.5, 'position_risk': 0.5, 'emotional_risk': 0.5, 'overall_risk': 0.5}
    
    async def _apply_risk_management(self, decision: Dict[str, Any], 
                                   risk_assessment: Dict[str, float]) -> Dict[str, Any]:
        """Apply risk management rules to the decision"""
        try:
            final_decision = decision.copy()
            
            # Check minimum confidence threshold
            if decision.get('confidence', 0) < self.min_confidence:
                final_decision['action'] = 'hold'
                final_decision['reasoning'].append('Confidence below minimum threshold')
                return final_decision
            
            # Check overall risk
            if risk_assessment.get('overall_risk', 0) > 0.8:
                final_decision['action'] = 'hold'
                final_decision['reasoning'].append('Overall risk too high')
                return final_decision
            
            # Calculate position size based on risk
            if final_decision['action'] in ['buy', 'sell']:
                base_position_size = self.max_position_size
                risk_adjusted_size = base_position_size * (1 - risk_assessment.get('overall_risk', 0.5))
                
                final_decision['quantity'] = self.portfolio_value * risk_adjusted_size
                final_decision['asset'] = 'BTC'  # Default asset
            
            return final_decision
            
        except Exception as e:
            logger.error(f"❌ Error applying risk management: {e}")
            return {'action': 'hold', 'confidence': 0.5, 'reasoning': ['Risk management error']}
    
    async def execute_trade(self, decision: TradingDecision) -> bool:
        """Execute the trading decision"""
        try:
            if decision.action == 'hold':
                return True
            
            logger.info(f"💰 {self.entity_id} executing {decision.action} for {decision.asset}")
            
            # Execute through Andromeda ADO
            if self.andromeda_ado:
                trade_data = {
                    'entity_id': self.entity_id,
                    'action': decision.action,
                    'asset': decision.asset,
                    'quantity': decision.quantity,
                    'price': decision.price,
                    'timestamp': decision.timestamp.isoformat()
                }
                
                # Submit trade to ADO (simulated)
                success = await self._simulate_trade_execution(trade_data)
                
                if success:
                    # Update positions
                    await self._update_positions(decision)
                    
                    # Record trade
                    self.trading_history.append(decision)
                    
                    # Learn from experience
                    await self.consciousness_engine.learn_from_experience({
                        'type': 'trade_execution',
                        'action': decision.action,
                        'confidence': decision.confidence,
                        'success': True
                    })
                    
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Error executing trade: {e}")
            return False
    
    async def _simulate_trade_execution(self, trade_data: Dict[str, Any]) -> bool:
        """Simulate trade execution for demo purposes"""
        try:
            # Simulate execution delay
            await asyncio.sleep(0.1)
            
            # Simulate 95% success rate
            success = np.random.random() > 0.05
            
            if success:
                logger.info(f"✅ Trade executed: {trade_data['action']} {trade_data['quantity']} {trade_data['asset']}")
            else:
                logger.warning(f"⚠️ Trade failed: {trade_data['action']} {trade_data['asset']}")
            
            return success
            
        except Exception as e:
            logger.error(f"❌ Error simulating trade execution: {e}")
            return False
    
    async def _update_positions(self, decision: TradingDecision):
        """Update position tracking"""
        try:
            asset = decision.asset
            
            if decision.action == 'buy':
                if asset in self.positions:
                    # Add to existing position
                    pos = self.positions[asset]
                    total_value = pos.quantity * pos.entry_price + decision.quantity * decision.price
                    total_quantity = pos.quantity + decision.quantity
                    pos.entry_price = total_value / total_quantity
                    pos.quantity = total_quantity
                else:
                    # Create new position
                    self.positions[asset] = Position(
                        asset=asset,
                        quantity=decision.quantity,
                        entry_price=decision.price,
                        entry_time=decision.timestamp,
                        current_price=decision.price,
                        unrealized_pnl=0.0,
                        realized_pnl=0.0
                    )
            
            elif decision.action == 'sell':
                if asset in self.positions:
                    pos = self.positions[asset]
                    if decision.quantity >= pos.quantity:
                        # Close entire position
                        pos.realized_pnl = (decision.price - pos.entry_price) * pos.quantity
                        del self.positions[asset]
                    else:
                        # Partial close
                        pos.realized_pnl += (decision.price - pos.entry_price) * decision.quantity
                        pos.quantity -= decision.quantity
            
        except Exception as e:
            logger.error(f"❌ Error updating positions: {e}")
    
    def _create_hold_decision(self) -> TradingDecision:
        """Create a default hold decision"""
        return TradingDecision(
            entity_id=self.entity_id,
            timestamp=datetime.now(),
            action='hold',
            asset='BTC',
            quantity=0,
            price=0,
            confidence=0.5,
            reasoning=['Default hold decision'],
            consciousness_factors={},
            risk_assessment={}
        )
    
    def get_portfolio_status(self) -> Dict[str, Any]:
        """Get current portfolio status"""
        try:
            total_unrealized_pnl = sum(pos.unrealized_pnl for pos in self.positions.values())
            total_realized_pnl = sum(pos.realized_pnl for pos in self.positions.values())
            
            return {
                'entity_id': self.entity_id,
                'portfolio_value': self.portfolio_value,
                'positions': len(self.positions),
                'total_unrealized_pnl': total_unrealized_pnl,
                'total_realized_pnl': total_realized_pnl,
                'total_trades': len(self.trading_history),
                'performance_metrics': self.performance_metrics
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting portfolio status: {e}")
            return {}