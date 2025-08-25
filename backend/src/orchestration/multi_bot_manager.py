"""
Multi-Bot Orchestration System
Manages multiple parallel arbitrage bots for maximum efficiency
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Set
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import json
import uuid
from collections import defaultdict
import psutil
import numpy as np

logger = logging.getLogger(__name__)

class BotStatus(Enum):
    """Bot status states"""
    IDLE = "idle"
    SCANNING = "scanning"
    EXECUTING = "executing"
    PAUSED = "paused"
    ERROR = "error"
    STOPPED = "stopped"

class BotStrategy(Enum):
    """Bot trading strategies"""
    AGGRESSIVE = "aggressive"  # High risk, high reward
    CONSERVATIVE = "conservative"  # Low risk, steady profits
    BALANCED = "balanced"  # Medium risk/reward
    SCALPING = "scalping"  # Many small trades
    WHALE_HUNTING = "whale_hunting"  # Large opportunities only

@dataclass
class BotInstance:
    """Individual bot instance"""
    id: str
    name: str
    strategy: BotStrategy
    status: BotStatus
    pairs: List[str]
    exchanges: List[str]
    created_at: datetime
    stats: Dict[str, Any] = field(default_factory=dict)
    config: Dict[str, Any] = field(default_factory=dict)
    process_id: Optional[int] = None
    last_heartbeat: Optional[datetime] = None

class MultiBotManager:
    """
    Orchestrates multiple arbitrage bots running in parallel
    """
    
    def __init__(self, max_bots: int = 10):
        self.max_bots = max_bots
        self.bots = {}
        self.bot_processes = {}
        self.bot_queues = {}
        self.is_running = False
        
        # Resource management
        self.resource_limits = {
            'max_cpu_percent': 80,
            'max_memory_percent': 70,
            'max_network_bandwidth': 100  # Mbps
        }
        
        # Bot allocation strategy
        self.allocation_strategy = 'dynamic'  # 'static', 'dynamic', 'adaptive'
        
        # Performance tracking
        self.global_stats = {
            'total_trades': 0,
            'total_profit': 0,
            'total_volume': 0,
            'success_rate': 0,
            'active_bots': 0
        }
        
        # Coordination locks
        self.execution_lock = asyncio.Lock()
        self.opportunity_assignments = {}
        
    async def initialize(self):
        """Initialize the multi-bot system"""
        logger.info(f"Initializing multi-bot manager with max {self.max_bots} bots")
        
        # Start resource monitor
        asyncio.create_task(self._monitor_resources())
        
        # Start coordinator
        asyncio.create_task(self._coordinate_bots())
        
        # Start performance tracker
        asyncio.create_task(self._track_performance())
        
        self.is_running = True
        
        # Create initial bot pool
        await self._create_bot_pool()
        
        logger.info("Multi-bot manager initialized")
    
    async def _create_bot_pool(self):
        """Create initial pool of bots with different strategies"""
        strategies_distribution = {
            BotStrategy.AGGRESSIVE: 2,
            BotStrategy.CONSERVATIVE: 3,
            BotStrategy.BALANCED: 3,
            BotStrategy.SCALPING: 1,
            BotStrategy.WHALE_HUNTING: 1
        }
        
        for strategy, count in strategies_distribution.items():
            for i in range(min(count, self.max_bots - len(self.bots))):
                bot_config = self._get_strategy_config(strategy)
                await self.create_bot(
                    name=f"{strategy.value}_bot_{i+1}",
                    strategy=strategy,
                    config=bot_config
                )
    
    def _get_strategy_config(self, strategy: BotStrategy) -> Dict[str, Any]:
        """Get configuration for a specific strategy"""
        configs = {
            BotStrategy.AGGRESSIVE: {
                'min_profit_threshold': 20,  # $20 minimum
                'max_gas_price': 150,  # 150 gwei max
                'slippage_tolerance': 0.03,  # 3%
                'max_position_size': 100000,  # $100k max
                'risk_score_threshold': 80,  # Accept high risk
                'execution_speed': 'instant',
                'use_flashbots': True
            },
            BotStrategy.CONSERVATIVE: {
                'min_profit_threshold': 100,  # $100 minimum
                'max_gas_price': 50,  # 50 gwei max
                'slippage_tolerance': 0.01,  # 1%
                'max_position_size': 50000,  # $50k max
                'risk_score_threshold': 30,  # Low risk only
                'execution_speed': 'normal',
                'use_flashbots': True
            },
            BotStrategy.BALANCED: {
                'min_profit_threshold': 50,
                'max_gas_price': 80,
                'slippage_tolerance': 0.02,
                'max_position_size': 75000,
                'risk_score_threshold': 50,
                'execution_speed': 'fast',
                'use_flashbots': True
            },
            BotStrategy.SCALPING: {
                'min_profit_threshold': 10,  # Very small profits
                'max_gas_price': 100,
                'slippage_tolerance': 0.005,  # 0.5%
                'max_position_size': 25000,  # Small positions
                'risk_score_threshold': 40,
                'execution_speed': 'instant',
                'use_flashbots': False  # Speed over privacy
            },
            BotStrategy.WHALE_HUNTING: {
                'min_profit_threshold': 500,  # Large profits only
                'max_gas_price': 200,  # Will pay high gas
                'slippage_tolerance': 0.05,  # 5%
                'max_position_size': 500000,  # $500k positions
                'risk_score_threshold': 70,
                'execution_speed': 'instant',
                'use_flashbots': True,
                'whale_detection': True
            }
        }
        
        return configs.get(strategy, configs[BotStrategy.BALANCED])
    
    async def create_bot(self, 
                        name: str,
                        strategy: BotStrategy,
                        pairs: List[str] = None,
                        exchanges: List[str] = None,
                        config: Dict[str, Any] = None) -> BotInstance:
        """Create a new bot instance"""
        
        if len(self.bots) >= self.max_bots:
            raise ValueError(f"Maximum number of bots ({self.max_bots}) reached")
        
        bot_id = str(uuid.uuid4())
        
        # Default pairs and exchanges if not specified
        if not pairs:
            pairs = self._get_optimal_pairs(strategy)
        
        if not exchanges:
            exchanges = self._get_optimal_exchanges(strategy)
        
        bot = BotInstance(
            id=bot_id,
            name=name,
            strategy=strategy,
            status=BotStatus.IDLE,
            pairs=pairs,
            exchanges=exchanges,
            created_at=datetime.now(),
            config=config or {}
        )
        
        # Start bot process
        await self._start_bot_process(bot)
        
        self.bots[bot_id] = bot
        self.global_stats['active_bots'] = len(self.bots)
        
        logger.info(f"Created bot: {name} (ID: {bot_id}, Strategy: {strategy.value})")
        
        return bot
    
    async def _start_bot_process(self, bot: BotInstance):
        """Start a bot in a separate process"""
        try:
            # Create communication queue
            queue = asyncio.Queue()
            self.bot_queues[bot.id] = queue
            
            # Start bot coroutine
            task = asyncio.create_task(self._run_bot(bot))
            self.bot_processes[bot.id] = task
            
            bot.status = BotStatus.SCANNING
            bot.last_heartbeat = datetime.now()
            
        except Exception as e:
            logger.error(f"Failed to start bot {bot.name}: {e}")
            bot.status = BotStatus.ERROR
    
    async def _run_bot(self, bot: BotInstance):
        """Run a bot instance"""
        logger.info(f"Starting bot {bot.name}")
        
        while self.is_running and bot.status != BotStatus.STOPPED:
            try:
                # Update heartbeat
                bot.last_heartbeat = datetime.now()
                
                if bot.status == BotStatus.PAUSED:
                    await asyncio.sleep(1)
                    continue
                
                # Get assigned opportunities
                opportunities = await self._get_bot_opportunities(bot)
                
                if opportunities:
                    bot.status = BotStatus.EXECUTING
                    
                    for opportunity in opportunities:
                        # Check if opportunity is still valid
                        if await self._validate_opportunity(opportunity, bot):
                            # Execute trade
                            result = await self._execute_trade(bot, opportunity)
                            
                            # Update stats
                            await self._update_bot_stats(bot, result)
                    
                    bot.status = BotStatus.SCANNING
                
                # Brief pause between scans
                await asyncio.sleep(0.1)
                
            except Exception as e:
                logger.error(f"Bot {bot.name} error: {e}")
                bot.status = BotStatus.ERROR
                await asyncio.sleep(5)
                bot.status = BotStatus.SCANNING
    
    async def _get_bot_opportunities(self, bot: BotInstance) -> List[Dict]:
        """Get opportunities assigned to this bot"""
        opportunities = []
        
        # Filter opportunities based on bot strategy and configuration
        all_opportunities = await self._fetch_all_opportunities()
        
        for opp in all_opportunities:
            # Check if opportunity matches bot's criteria
            if self._matches_bot_criteria(opp, bot):
                # Check if not already assigned to another bot
                if not self._is_opportunity_assigned(opp, bot):
                    opportunities.append(opp)
                    self._assign_opportunity(opp, bot)
        
        return opportunities
    
    def _matches_bot_criteria(self, opportunity: Dict, bot: BotInstance) -> bool:
        """Check if opportunity matches bot's criteria"""
        # Check pair
        if opportunity.get('pair') not in bot.pairs:
            return False
        
        # Check exchanges
        if not any(ex in bot.exchanges for ex in [opportunity.get('buy_exchange'), 
                                                   opportunity.get('sell_exchange')]):
            return False
        
        # Check profit threshold
        min_profit = bot.config.get('min_profit_threshold', 50)
        if opportunity.get('net_profit', 0) < min_profit:
            return False
        
        # Check risk score
        max_risk = bot.config.get('risk_score_threshold', 50)
        if opportunity.get('risk_score', 100) > max_risk:
            return False
        
        # Strategy-specific checks
        if bot.strategy == BotStrategy.WHALE_HUNTING:
            if opportunity.get('volume', 0) < 100000:  # Minimum $100k volume
                return False
        
        elif bot.strategy == BotStrategy.SCALPING:
            if opportunity.get('execution_time', float('inf')) > 1:  # Must be fast
                return False
        
        return True
    
    def _is_opportunity_assigned(self, opportunity: Dict, bot: BotInstance) -> bool:
        """Check if opportunity is already assigned to another bot"""
        opp_id = opportunity.get('id', str(opportunity))
        
        if opp_id in self.opportunity_assignments:
            assigned_bot_id = self.opportunity_assignments[opp_id]
            if assigned_bot_id != bot.id:
                # Check if assignment is still valid (not expired)
                assignment_time = self.opportunity_assignments.get(f"{opp_id}_time")
                if assignment_time and datetime.now() - assignment_time < timedelta(seconds=5):
                    return True
        
        return False
    
    def _assign_opportunity(self, opportunity: Dict, bot: BotInstance):
        """Assign opportunity to a bot"""
        opp_id = opportunity.get('id', str(opportunity))
        self.opportunity_assignments[opp_id] = bot.id
        self.opportunity_assignments[f"{opp_id}_time"] = datetime.now()
    
    async def _validate_opportunity(self, opportunity: Dict, bot: BotInstance) -> bool:
        """Validate opportunity is still profitable"""
        # Re-check current prices
        # This would fetch real-time data
        
        # For now, simple validation
        if opportunity.get('timestamp'):
            age = datetime.now() - opportunity['timestamp']
            if age > timedelta(seconds=30):  # Opportunity too old
                return False
        
        return True
    
    async def _execute_trade(self, bot: BotInstance, opportunity: Dict) -> Dict:
        """Execute a trade for the bot"""
        async with self.execution_lock:
            # Simulate trade execution
            # In production, this would call the flash loan executor
            
            result = {
                'success': np.random.random() > 0.1,  # 90% success rate
                'profit': opportunity.get('net_profit', 0) if np.random.random() > 0.1 else 0,
                'gas_cost': np.random.uniform(20, 100),
                'execution_time': np.random.uniform(0.5, 3),
                'timestamp': datetime.now()
            }
            
            logger.info(f"Bot {bot.name} executed trade: {result}")
            
            return result
    
    async def _update_bot_stats(self, bot: BotInstance, result: Dict):
        """Update bot statistics"""
        if 'total_trades' not in bot.stats:
            bot.stats = {
                'total_trades': 0,
                'successful_trades': 0,
                'failed_trades': 0,
                'total_profit': 0,
                'total_gas_cost': 0,
                'average_execution_time': 0
            }
        
        bot.stats['total_trades'] += 1
        
        if result['success']:
            bot.stats['successful_trades'] += 1
            bot.stats['total_profit'] += result['profit']
        else:
            bot.stats['failed_trades'] += 1
        
        bot.stats['total_gas_cost'] += result['gas_cost']
        
        # Update average execution time
        prev_avg = bot.stats['average_execution_time']
        n = bot.stats['total_trades']
        bot.stats['average_execution_time'] = (prev_avg * (n-1) + result['execution_time']) / n
        
        # Update global stats
        self.global_stats['total_trades'] += 1
        self.global_stats['total_profit'] += result.get('profit', 0)
    
    async def _fetch_all_opportunities(self) -> List[Dict]:
        """Fetch all available opportunities"""
        # This would connect to the opportunity scanner
        # For now, return mock data
        
        opportunities = []
        
        for i in range(np.random.randint(5, 15)):
            opportunities.append({
                'id': str(uuid.uuid4()),
                'pair': np.random.choice(['ETH/USDT', 'BTC/USDT', 'LINK/USDT']),
                'buy_exchange': np.random.choice(['uniswap', 'sushiswap', 'pancakeswap']),
                'sell_exchange': np.random.choice(['uniswap', 'sushiswap', 'pancakeswap']),
                'net_profit': np.random.uniform(10, 500),
                'risk_score': np.random.uniform(10, 90),
                'volume': np.random.uniform(10000, 500000),
                'execution_time': np.random.uniform(0.1, 5),
                'timestamp': datetime.now()
            })
        
        return opportunities
    
    def _get_optimal_pairs(self, strategy: BotStrategy) -> List[str]:
        """Get optimal trading pairs for a strategy"""
        all_pairs = ['ETH/USDT', 'BTC/USDT', 'LINK/USDT', 'UNI/USDT', 'AAVE/USDT']
        
        if strategy == BotStrategy.WHALE_HUNTING:
            return ['BTC/USDT', 'ETH/USDT']  # High liquidity pairs
        elif strategy == BotStrategy.SCALPING:
            return all_pairs  # All pairs for more opportunities
        else:
            return all_pairs[:3]  # Top 3 pairs
    
    def _get_optimal_exchanges(self, strategy: BotStrategy) -> List[str]:
        """Get optimal exchanges for a strategy"""
        all_exchanges = ['uniswap', 'sushiswap', 'pancakeswap', 'curve', 'balancer']
        
        if strategy == BotStrategy.CONSERVATIVE:
            return ['uniswap', 'curve']  # Most reliable
        elif strategy == BotStrategy.AGGRESSIVE:
            return all_exchanges  # All exchanges
        else:
            return all_exchanges[:3]
    
    async def _coordinate_bots(self):
        """Coordinate bots to avoid conflicts"""
        while self.is_running:
            try:
                # Clean up expired opportunity assignments
                now = datetime.now()
                expired = []
                
                for key in list(self.opportunity_assignments.keys()):
                    if '_time' in key:
                        continue
                    
                    time_key = f"{key}_time"
                    if time_key in self.opportunity_assignments:
                        if now - self.opportunity_assignments[time_key] > timedelta(seconds=10):
                            expired.append(key)
                            expired.append(time_key)
                
                for key in expired:
                    del self.opportunity_assignments[key]
                
                # Rebalance bot assignments if needed
                if self.allocation_strategy == 'dynamic':
                    await self._rebalance_bots()
                
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"Coordination error: {e}")
                await asyncio.sleep(5)
    
    async def _rebalance_bots(self):
        """Rebalance bot allocations based on performance"""
        # Get bot performance metrics
        bot_performances = []
        
        for bot_id, bot in self.bots.items():
            if bot.stats.get('total_trades', 0) > 0:
                success_rate = bot.stats['successful_trades'] / bot.stats['total_trades']
                profit_per_trade = bot.stats['total_profit'] / bot.stats['total_trades']
                
                performance_score = success_rate * 0.4 + min(profit_per_trade / 100, 1) * 0.6
                bot_performances.append((bot_id, performance_score))
        
        if not bot_performances:
            return
        
        # Sort by performance
        bot_performances.sort(key=lambda x: x[1], reverse=True)
        
        # Allocate more resources to better performing bots
        for i, (bot_id, score) in enumerate(bot_performances):
            bot = self.bots[bot_id]
            
            if i < len(bot_performances) // 3:  # Top third
                # Increase limits for top performers
                bot.config['max_position_size'] = bot.config.get('max_position_size', 50000) * 1.1
            elif i > 2 * len(bot_performances) // 3:  # Bottom third
                # Decrease limits for poor performers
                bot.config['max_position_size'] = bot.config.get('max_position_size', 50000) * 0.9
    
    async def _monitor_resources(self):
        """Monitor system resources"""
        while self.is_running:
            try:
                # Get system metrics
                cpu_percent = psutil.cpu_percent(interval=1)
                memory_percent = psutil.virtual_memory().percent
                
                # Check if we're exceeding limits
                if cpu_percent > self.resource_limits['max_cpu_percent']:
                    logger.warning(f"High CPU usage: {cpu_percent}%")
                    await self._throttle_bots()
                
                if memory_percent > self.resource_limits['max_memory_percent']:
                    logger.warning(f"High memory usage: {memory_percent}%")
                    await self._reduce_bot_count()
                
                # Check bot health
                for bot_id, bot in list(self.bots.items()):
                    if bot.last_heartbeat:
                        if datetime.now() - bot.last_heartbeat > timedelta(seconds=30):
                            logger.warning(f"Bot {bot.name} appears unresponsive")
                            await self.restart_bot(bot_id)
                
                await asyncio.sleep(10)
                
            except Exception as e:
                logger.error(f"Resource monitor error: {e}")
                await asyncio.sleep(10)
    
    async def _throttle_bots(self):
        """Throttle bots to reduce CPU usage"""
        for bot in self.bots.values():
            if bot.status == BotStatus.SCANNING:
                bot.status = BotStatus.PAUSED
        
        await asyncio.sleep(5)  # Pause for 5 seconds
        
        for bot in self.bots.values():
            if bot.status == BotStatus.PAUSED:
                bot.status = BotStatus.SCANNING
    
    async def _reduce_bot_count(self):
        """Reduce number of active bots"""
        # Stop the least performing bot
        if len(self.bots) > 1:
            worst_bot = min(
                self.bots.values(),
                key=lambda b: b.stats.get('total_profit', 0)
            )
            
            await self.stop_bot(worst_bot.id)
    
    async def _track_performance(self):
        """Track overall system performance"""
        while self.is_running:
            try:
                # Calculate global metrics
                total_success = sum(b.stats.get('successful_trades', 0) for b in self.bots.values())
                total_trades = sum(b.stats.get('total_trades', 0) for b in self.bots.values())
                
                if total_trades > 0:
                    self.global_stats['success_rate'] = total_success / total_trades
                
                self.global_stats['total_volume'] = sum(
                    b.stats.get('total_trades', 0) * b.config.get('max_position_size', 50000)
                    for b in self.bots.values()
                )
                
                # Log performance
                logger.info(f"Global stats: {self.global_stats}")
                
                await asyncio.sleep(60)  # Update every minute
                
            except Exception as e:
                logger.error(f"Performance tracking error: {e}")
                await asyncio.sleep(60)
    
    async def stop_bot(self, bot_id: str):
        """Stop a specific bot"""
        if bot_id in self.bots:
            bot = self.bots[bot_id]
            bot.status = BotStatus.STOPPED
            
            # Cancel bot process
            if bot_id in self.bot_processes:
                self.bot_processes[bot_id].cancel()
                del self.bot_processes[bot_id]
            
            # Remove from active bots
            del self.bots[bot_id]
            
            self.global_stats['active_bots'] = len(self.bots)
            
            logger.info(f"Stopped bot: {bot.name}")
    
    async def restart_bot(self, bot_id: str):
        """Restart a specific bot"""
        if bot_id in self.bots:
            bot = self.bots[bot_id]
            
            # Stop the bot
            if bot_id in self.bot_processes:
                self.bot_processes[bot_id].cancel()
            
            # Restart
            await self._start_bot_process(bot)
            
            logger.info(f"Restarted bot: {bot.name}")
    
    async def pause_all_bots(self):
        """Pause all bots"""
        for bot in self.bots.values():
            bot.status = BotStatus.PAUSED
        
        logger.info("All bots paused")
    
    async def resume_all_bots(self):
        """Resume all bots"""
        for bot in self.bots.values():
            if bot.status == BotStatus.PAUSED:
                bot.status = BotStatus.SCANNING
        
        logger.info("All bots resumed")
    
    async def shutdown(self):
        """Shutdown the multi-bot system"""
        logger.info("Shutting down multi-bot manager")
        
        self.is_running = False
        
        # Stop all bots
        for bot_id in list(self.bots.keys()):
            await self.stop_bot(bot_id)
        
        logger.info("Multi-bot manager shutdown complete")
    
    def get_bot_status(self, bot_id: str) -> Optional[Dict]:
        """Get status of a specific bot"""
        if bot_id in self.bots:
            bot = self.bots[bot_id]
            return {
                'id': bot.id,
                'name': bot.name,
                'strategy': bot.strategy.value,
                'status': bot.status.value,
                'stats': bot.stats,
                'last_heartbeat': bot.last_heartbeat.isoformat() if bot.last_heartbeat else None
            }
        return None
    
    def get_all_bot_status(self) -> List[Dict]:
        """Get status of all bots"""
        return [self.get_bot_status(bot_id) for bot_id in self.bots.keys()]
    
    def get_global_stats(self) -> Dict:
        """Get global statistics"""
        return self.global_stats.copy()


# Singleton instance
multi_bot_manager = MultiBotManager()
