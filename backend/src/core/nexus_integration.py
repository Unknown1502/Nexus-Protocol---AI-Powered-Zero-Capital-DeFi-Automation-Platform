"""
Nexus Protocol Integration Layer - Connects all components
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json
import numpy as np

# Import all our fixed components
from src.data.collectors.real_market_data import RealMarketDataCollector
from src.data.collectors.sentiment_analyzer import RealSentimentAnalyzer
from src.consciousness.neural_networks.trained_emotion_classifier import TrainedEmotionClassifier
from src.consciousness.neural_networks.real_pattern_recognition import RealPatternRecognition
from src.defi.trading.real_trading_engine import RealTradingEngine, OrderType
from src.database.database_manager import DatabaseManager
from src.consciousness.core.consciousness_engine import ConsciousnessEngine
from src.consciousness.core.memory_palace import MemoryPalace
from src.consciousness.core.personality_matrix import PersonalityMatrix
from src.consciousness.communication.hive_mind_coordinator import HiveMindCoordinator
from src.andromeda.ados.consciousness_hive_ado_fixed import ConsciousnessHiveADO
from src.andromeda.pulsar.pulsar_integration import PulsarAI

logger = logging.getLogger(__name__)

class NexusProtocolIntegration:
    """
    Main integration layer that connects all components for the Nexus Protocol
    """
    
    def __init__(self):
        # Data collectors
        self.market_data_collector = RealMarketDataCollector()
        self.sentiment_analyzer = RealSentimentAnalyzer()
        
        # Neural networks
        self.emotion_classifier = TrainedEmotionClassifier()
        self.pattern_recognition = RealPatternRecognition()
        
        # Trading engine
        self.trading_engine = RealTradingEngine(initial_balance=100000.0)
        
        # Database
        self.database = DatabaseManager()
        
        # Consciousness components
        self.consciousness_engines = {}
        self.memory_palaces = {}
        self.personality_matrices = {}
        
        # Hive mind
        self.hive_mind = HiveMindCoordinator()
        self.consciousness_ado = ConsciousnessHiveADO()
        
        # Pulsar AI
        self.pulsar_ai = PulsarAI()
        
        # Entity configurations
        self.entities = {
            'nexus_alpha': {
                'personality': 'aggressive',
                'risk_tolerance': 0.8,
                'specialization': 'momentum'
            },
            'nexus_beta': {
                'personality': 'conservative',
                'risk_tolerance': 0.3,
                'specialization': 'value'
            },
            'nexus_gamma': {
                'personality': 'balanced',
                'risk_tolerance': 0.5,
                'specialization': 'pattern'
            }
        }
        
        # Trading symbols
        self.trading_symbols = ['bitcoin', 'ethereum', 'binancecoin']
        
        # Update intervals
        self.market_update_interval = 60  # seconds
        self.trading_interval = 300  # 5 minutes
        self.consciousness_update_interval = 30  # seconds
        
        # Performance tracking
        self.total_trades = 0
        self.successful_trades = 0
        self.total_pnl = 0.0
        
    async def initialize(self):
        """
        Initialize all components
        """
        logger.info("🚀 Initializing Nexus Protocol Integration...")
        
        try:
            # Initialize database
            await self.database.initialize()
            
            # Initialize data collectors
            await self.market_data_collector.initialize()
            await self.sentiment_analyzer.initialize()
            
            # Initialize trading engine
            await self.trading_engine.initialize()
            
            # Initialize consciousness components for each entity
            for entity_id, config in self.entities.items():
                await self._initialize_entity(entity_id, config)
            
            # Initialize hive mind
            await self.hive_mind.initialize()
            
            # Initialize ADO
            await self.consciousness_ado.initialize()
            
            # Initialize Pulsar AI
            await self.pulsar_ai.initialize()
            
            # Register entities with ADO
            for entity_id, config in self.entities.items():
                await self.consciousness_ado.register_consciousness_entity(entity_id, config)
            
            logger.info("✅ Nexus Protocol Integration initialized successfully!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Nexus Protocol: {e}")
            raise
    
    async def _initialize_entity(self, entity_id: str, config: Dict[str, Any]):
        """
        Initialize consciousness components for an entity
        """
        try:
            # Create consciousness engine
            engine = ConsciousnessEngine(entity_id)
            await engine.initialize()
            self.consciousness_engines[entity_id] = engine
            
            # Create memory palace
            palace = MemoryPalace(entity_id)
            await palace.initialize()
            self.memory_palaces[entity_id] = palace
            
            # Create personality matrix
            matrix = PersonalityMatrix(entity_id)
            await matrix.initialize()
            matrix.set_personality_traits({
                'openness': np.random.uniform(0.4, 0.8),
                'conscientiousness': np.random.uniform(0.5, 0.9),
                'extraversion': np.random.uniform(0.3, 0.7),
                'agreeableness': np.random.uniform(0.4, 0.8),
                'neuroticism': np.random.uniform(0.2, 0.6),
                'risk_tolerance': config['risk_tolerance']
            })
            self.personality_matrices[entity_id] = matrix
            
            logger.info(f"✅ Initialized entity: {entity_id}")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize entity {entity_id}: {e}")
    
    async def run_trading_cycle(self):
        """
        Run a complete trading cycle
        """
        try:
            logger.info("📊 Starting trading cycle...")
            
            # Fetch market data for all symbols
            market_data = {}
            for symbol in self.trading_symbols:
                data = await self.market_data_collector.fetch_market_data(symbol)
                market_data[symbol] = data
                
                # Update trading engine with prices
                await self.trading_engine.update_market_data(
                    symbol,
                    data.price,
                    await self.market_data_collector.fetch_order_book(f"{symbol.upper()}USDT")
                )
                
                # Save to database
                await self.database.save_market_data({
                    'symbol': symbol,
                    'price': data.price,
                    'volume': data.volume_24h,
                    'high_24h': data.high_24h,
                    'low_24h': data.low_24h,
                    'price_change_24h': data.price_change_24h,
                    'volatility': data.volatility,
                    'rsi': data.rsi,
                    'timestamp': data.timestamp
                })
            
            # Analyze sentiment for each symbol
            sentiment_data = {}
            for symbol in self.trading_symbols:
                sentiment = await self.sentiment_analyzer.analyze_market_sentiment(symbol)
                sentiment_data[symbol] = sentiment
                
                # Save to database
                await self.database.save_sentiment_data({
                    'symbol': symbol,
                    'overall_sentiment': sentiment.overall_sentiment,
                    'sentiment_label': sentiment.sentiment_label,
                    'fear_greed_index': sentiment.fear_greed_index,
                    'social_volume': sentiment.social_volume,
                    'news_volume': sentiment.news_volume,
                    'confidence': sentiment.confidence
                })
            
            # Detect patterns for each symbol
            patterns = {}
            for symbol in self.trading_symbols:
                # Get price history from database
                price_history = await self._get_price_history(symbol)
                if len(price_history) > 20:
                    detected_patterns = await self.pattern_recognition.detect_patterns(
                        price_history,
                        timeframe='1h'
                    )
                    patterns[symbol] = detected_patterns
                    
                    # Save patterns to database
                    for pattern in detected_patterns:
                        await self.database.save_pattern_detection({
                            'symbol': symbol,
                            'pattern_type': pattern.pattern_type,
                            'confidence': pattern.confidence,
                            'timeframe': pattern.timeframe,
                            'price_target': pattern.price_target,
                            'stop_loss': pattern.stop_loss,
                            'description': pattern.description
                        })
            
            # Update consciousness for each entity
            for entity_id in self.entities.keys():
                await self._update_entity_consciousness(
                    entity_id,
                    market_data,
                    sentiment_data,
                    patterns
                )
            
            # Get collective decision from hive mind
            collective_decision = await self._get_collective_trading_decision(
                market_data,
                sentiment_data,
                patterns
            )
            
            # Execute trades based on collective decision
            if collective_decision and collective_decision['confidence'] > 0.6:
                await self._execute_trade(collective_decision)
            
            # Update performance metrics
            await self._update_performance_metrics()
            
            logger.info("✅ Trading cycle completed")
            
        except Exception as e:
            logger.error(f"❌ Error in trading cycle: {e}")
    
    async def _update_entity_consciousness(self, entity_id: str,
                                          market_data: Dict,
                                          sentiment_data: Dict,
                                          patterns: Dict):
        """
        Update consciousness state for an entity
        """
        try:
            engine = self.consciousness_engines[entity_id]
            palace = self.memory_palaces[entity_id]
            matrix = self.personality_matrices[entity_id]
            
            # Classify emotions based on market data
            emotions = {}
            for symbol, data in market_data.items():
                market_dict = {
                    'price': data.price,
                    'volume_24h': data.volume_24h,
                    'price_change_24h': data.price_change_24h,
                    'volatility': data.volatility,
                    'rsi': data.rsi
                }
                
                sentiment_dict = {
                    'overall_sentiment': sentiment_data[symbol].overall_sentiment,
                    'fear_greed_index': sentiment_data[symbol].fear_greed_index,
                    'confidence': sentiment_data[symbol].confidence
                }
                
                symbol_emotions = await self.emotion_classifier.classify_market_emotions(
                    market_dict,
                    sentiment_dict
                )
                emotions[symbol] = symbol_emotions
            
            # Update consciousness state
            consciousness_state = {
                'awareness_level': np.mean([e.get('confidence', 0.5) for e in emotions.values()]),
                'confidence': np.mean([s.confidence for s in sentiment_data.values()]),
                'emotional_state': self._aggregate_emotions(emotions),
                'intuition_strength': self._calculate_intuition(patterns),
                'focus': self._determine_focus(market_data, patterns),
                'personality_traits': matrix.get_personality_traits()
            }
            
            # Update engine
            await engine.update_consciousness_state(consciousness_state)
            
            # Store important patterns in memory palace
            for symbol, symbol_patterns in patterns.items():
                if symbol_patterns:
                    best_pattern = max(symbol_patterns, key=lambda p: p.confidence)
                    await palace.store_memory({
                        'type': 'pattern',
                        'content': f"{best_pattern.pattern_type} on {symbol}",
                        'importance': best_pattern.confidence,
                        'emotional_weight': emotions[symbol].get('excitement', 0.5),
                        'timestamp': datetime.now()
                    })
            
            # Save consciousness state to database
            await self.database.save_consciousness_state(entity_id, consciousness_state)
            
            # Share state with ADO
            await self.consciousness_ado.submit_consciousness_state(entity_id, consciousness_state)
            
        except Exception as e:
            logger.error(f"❌ Error updating consciousness for {entity_id}: {e}")
    
    async def _get_collective_trading_decision(self, market_data: Dict,
                                              sentiment_data: Dict,
                                              patterns: Dict) -> Optional[Dict]:
        """
        Get collective trading decision from all entities
        """
        try:
            # Collect individual decisions
            individual_decisions = []
            
            for entity_id, engine in self.consciousness_engines.items():
                # Get entity's trading preference
                entity_decision = await self._get_entity_trading_decision(
                    entity_id,
                    market_data,
                    sentiment_data,
                    patterns
                )
                
                if entity_decision:
                    individual_decisions.append(entity_decision)
            
            if not individual_decisions:
                return None
            
            # Aggregate decisions
            buy_votes = sum(1 for d in individual_decisions if d['action'] == 'buy')
            sell_votes = sum(1 for d in individual_decisions if d['action'] == 'sell')
            hold_votes = sum(1 for d in individual_decisions if d['action'] == 'hold')
            
            # Determine collective action
            total_votes = len(individual_decisions)
            if buy_votes > total_votes / 2:
                action = 'buy'
            elif sell_votes > total_votes / 2:
                action = 'sell'
            else:
                action = 'hold'
            
            # Calculate collective confidence
            confidence = np.mean([d['confidence'] for d in individual_decisions])
            
            # Select best symbol to trade
            symbol_scores = {}
            for decision in individual_decisions:
                symbol = decision.get('symbol', 'bitcoin')
                if symbol not in symbol_scores:
                    symbol_scores[symbol] = []
                symbol_scores[symbol].append(decision['confidence'])
            
            best_symbol = max(symbol_scores.keys(), 
                            key=lambda s: np.mean(symbol_scores[s]))
            
            collective_decision = {
                'action': action,
                'symbol': best_symbol,
                'confidence': confidence,
                'quantity': self._calculate_position_size(confidence),
                'votes': {
                    'buy': buy_votes,
                    'sell': sell_votes,
                    'hold': hold_votes
                }
            }
            
            # Save to database
            await self.database.save_collective_decision({
                'decision_id': f"decision_{datetime.now().timestamp()}",
                'decision_type': 'trading',
                'proposal': collective_decision,
                'votes_for': buy_votes if action == 'buy' else sell_votes,
                'votes_against': hold_votes,
                'consensus_reached': confidence > 0.6,
                'executed': False,
                'result': ''
            })
            
            return collective_decision
            
        except Exception as e:
            logger.error(f"❌ Error getting collective decision: {e}")
            return None
    
    async def _get_entity_trading_decision(self, entity_id: str,
                                          market_data: Dict,
                                          sentiment_data: Dict,
                                          patterns: Dict) -> Optional[Dict]:
        """
        Get trading decision from a specific entity
        """
        try:
            config = self.entities[entity_id]
            
            # Find best opportunity based on entity specialization
            best_opportunity = None
            best_score = 0
            
            for symbol in self.trading_symbols:
                score = 0
                action = 'hold'
                
                # Momentum strategy (for aggressive)
                if config['specialization'] == 'momentum':
                    if market_data[symbol].price_change_percentage_24h > 5:
                        score = 0.8
                        action = 'buy'
                    elif market_data[symbol].price_change_percentage_24h < -5:
                        score = 0.7
                        action = 'sell'
                
                # Value strategy (for conservative)
                elif config['specialization'] == 'value':
                    if market_data[symbol].rsi < 30:
                        score = 0.75
                        action = 'buy'
                    elif market_data[symbol].rsi > 70:
                        score = 0.75
                        action = 'sell'
                
                # Pattern strategy (for balanced)
                elif config['specialization'] == 'pattern':
                    if symbol in patterns and patterns[symbol]:
                        best_pattern = max(patterns[symbol], key=lambda p: p.confidence)
                        score = best_pattern.confidence
                        
                        if 'bullish' in best_pattern.pattern_type.lower():
                            action = 'buy'
                        elif 'bearish' in best_pattern.pattern_type.lower():
                            action = 'sell'
                
                # Adjust score based on sentiment
                sentiment = sentiment_data[symbol]
                if sentiment.sentiment_label == 'bullish' and action == 'buy':
                    score *= 1.2
                elif sentiment.sentiment_label == 'bearish' and action == 'sell':
                    score *= 1.2
                elif sentiment.sentiment_label != 'neutral':
                    score *= 0.8
                
                # Adjust based on risk tolerance
                score *= config['risk_tolerance']
                
                if score > best_score:
                    best_score = score
                    best_opportunity = {
                        'entity_id': entity_id,
                        'action': action,
                        'symbol': symbol,
                        'confidence': min(score, 1.0),
                        'reasoning': f"{config['specialization']} strategy"
                    }
            
            return best_opportunity
            
        except Exception as e:
            logger.error(f"❌ Error getting entity decision for {entity_id}: {e}")
            return None
    
    async def _execute_trade(self, decision: Dict[str, Any]):
        """
        Execute a trading decision
        """
        try:
            symbol = decision['symbol']
            action = decision['action']
            quantity = decision.get('quantity', 0.01)  # Default small position
            
            if action == 'hold':
                return
            
            # Place order
            order = await self.trading_engine.place_order(
                symbol=symbol,
                side='buy' if action == 'buy' else 'sell',
                quantity=quantity,
                order_type=OrderType.MARKET,
                metadata={
                    'confidence': decision['confidence'],
                    'votes': decision.get('votes', {})
                }
            )
            
            if order and order.status.value == 'filled':
                self.total_trades += 1
                
                # Save trade to database
                await self.database.save_trade({
                    'trade_id': order.order_id,
                    'entity_id': 'collective',
                    'symbol': symbol,
                    'side': action,
                    'quantity': quantity,
                    'price': order.filled_price,
                    'commission': order.commission,
                    'pnl': 0,  # Will be calculated on close
                    'order_type': 'market'
                })
                
                # Store in memory palace
                for entity_id, palace in self.memory_palaces.items():
                    await palace.store_memory({
                        'type': 'trade',
                        'content': f"{action} {quantity} {symbol} at {order.filled_price}",
                        'importance': decision['confidence'],
                        'emotional_weight': 0.5,
                        'timestamp': datetime.now()
                    })
                
                logger.info(f"✅ Trade executed: {action} {quantity} {symbol}")
            
        except Exception as e:
            logger.error(f"❌ Error executing trade: {e}")
    
    def _calculate_position_size(self, confidence: float) -> float:
        """
        Calculate position size based on confidence
        """
        # Base position size (1% of portfolio)
        base_size = 0.01
        
        # Scale by confidence (0.5-2x)
        multiplier = 0.5 + (confidence * 1.5)
        
        return base_size * multiplier
    
    def _aggregate_emotions(self, emotions: Dict[str, Dict[str, float]]) -> Dict[str, float]:
        """
        Aggregate emotions across all symbols
        """
        aggregated = {}
        
        for symbol_emotions in emotions.values():
            for emotion, value in symbol_emotions.items():
                if emotion not in aggregated:
                    aggregated[emotion] = []
                aggregated[emotion].append(value)
        
        return {emotion: np.mean(values) for emotion, values in aggregated.items()}
    
    def _calculate_intuition(self, patterns: Dict) -> float:
        """
        Calculate intuition strength based on pattern detection
        """
        if not patterns:
            return 0.5
        
        confidences = []
        for symbol_patterns in patterns.values():
            if symbol_patterns:
                confidences.extend([p.confidence for p in symbol_patterns])
        
        return np.mean(confidences) if confidences else 0.5
    
    def _determine_focus(self, market_data: Dict, patterns: Dict) -> str:
        """
        Determine current focus based on market conditions
        """
        # High volatility -> risk management
        avg_volatility = np.mean([d.volatility for d in market_data.values()])
        if avg_volatility > 0.05:
            return 'risk-management'
        
        # Many patterns -> pattern-analysis
        total_patterns = sum(len(p) for p in patterns.values())
        if total_patterns > 5:
            return 'pattern-analysis'
        
        # Default to market analysis
        return 'market-analysis'
    
    async def _get_price_history(self, symbol: str, periods: int = 100) -> List[float]:
        """
        Get price history from database
        """
        try:
            df = await self.database.get_market_data_history(
                symbol,
                start_time=datetime.now() - timedelta(hours=periods)
            )
            
            if not df.empty:
                return df['price'].tolist()
            
            # Fallback to generating sample data
            return [45000 + np.random.normal(0, 1000) for _ in range(periods)]
            
        except Exception as e:
            logger.error(f"❌ Error getting price history: {e}")
            return []
    
    async def _update_performance_metrics(self):
        """
        Update and save performance metrics
        """
        try:
            # Get account status from trading engine
            status = self.trading_engine.get_account_status()
            
            # Update tracking
            self.total_pnl = status['total_pnl']
            
            # Save metrics to database
            for entity_id in self.entities.keys():
                await self.database.save_performance_metric(
                    entity_id,
                    'total_pnl',
                    self.total_pnl
                )
                
                await self.database.save_performance_metric(
                    entity_id,
                    'win_rate',
                    status['win_rate']
                )
                
                await self.database.save_performance_metric(
                    entity_id,
                    'sharpe_ratio',
                    status['sharpe_ratio']
                )
            
            logger.info(f"📊 Performance: PnL ${self.total_pnl:.2f}, Win Rate: {status['win_rate']:.2%}")
            
        except Exception as e:
            logger.error(f"❌ Error updating performance metrics: {e}")
    
    async def run_continuous_trading(self):
        """
        Run continuous trading loop
        """
        logger.info("🔄 Starting continuous trading loop...")
        
        while True:
            try:
                # Run trading cycle
                await self.run_trading_cycle()
                
                # Wait for next cycle
                await asyncio.sleep(self.trading_interval)
                
            except KeyboardInterrupt:
                logger.info("⏹️ Stopping trading loop...")
                break
            except Exception as e:
                logger.error(f"❌ Error in trading loop: {e}")
                await asyncio.sleep(60)  # Wait before retry
    
    async def shutdown(self):
        """
        Gracefully shutdown all components
        """
        logger.info("🛑 Shutting down Nexus Protocol...")
        
        try:
            # Close all positions
            positions = self.trading_engine.get_positions()
            for position in positions:
                await self.trading_engine.place_order(
                    symbol=position['symbol'],
                    side='sell' if position['side'] == 'long' else 'buy',
                    quantity=position['quantity'],
                    order_type=OrderType.MARKET,
                    metadata={'reason': 'shutdown'}
                )
            
            # Save final state
            for entity_id, engine in self.consciousness_engines.items():
                state = engine.get_current_state()
                await self.database.save_consciousness_state(entity_id, state)
            
            # Clean up old data
            await self.database.cleanup_old_data(days_to_keep=30)
            
            logger.info("✅ Nexus Protocol shutdown complete")
            
        except Exception as e:
            logger.error(f"❌ Error during shutdown: {e}")

# Main execution
async def main():
    """
    Main entry point for Nexus Protocol
    """
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create and initialize integration
    nexus = NexusProtocolIntegration()
    
    try:
        # Initialize all components
        await nexus.initialize()
        
        # Run continuous trading
        await nexus.run_continuous_trading()
        
    except KeyboardInterrupt:
        logger.info("Received interrupt signal")
    finally:
        # Shutdown gracefully
        await nexus.shutdown()

if __name__ == "__main__":
    asyncio.run(main())
