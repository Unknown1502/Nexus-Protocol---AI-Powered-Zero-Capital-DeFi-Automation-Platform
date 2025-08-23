"""
Real Trading Performance Tracker
Tracks all trades, calculates P&L, and generates performance metrics
"""

import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TradingPerformanceTracker:
    """Track and analyze real trading performance"""
    
    def __init__(self, initial_capital: float = 100000):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.trades = []
        self.positions = {}
        self.performance_history = []
        self.daily_returns = []
        
        # Performance metrics
        self.metrics = {
            'total_return': 0.0,
            'total_return_pct': 0.0,
            'win_rate': 0.0,
            'profit_factor': 0.0,
            'sharpe_ratio': 0.0,
            'sortino_ratio': 0.0,
            'max_drawdown': 0.0,
            'max_drawdown_pct': 0.0,
            'total_trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'avg_win': 0.0,
            'avg_loss': 0.0,
            'best_trade': 0.0,
            'worst_trade': 0.0,
            'current_streak': 0,
            'max_win_streak': 0,
            'max_loss_streak': 0,
            'avg_trade_duration': 0.0,
            'risk_reward_ratio': 0.0,
            'expectancy': 0.0,
            'recovery_factor': 0.0,
            'calmar_ratio': 0.0
        }
        
        # Load historical trades if they exist
        self.load_trade_history()
    
    def record_trade(self, trade: Dict[str, Any]) -> Dict[str, Any]:
        """Record a new trade and calculate P&L"""
        try:
            # Trade structure
            trade_record = {
                'id': len(self.trades) + 1,
                'timestamp': trade.get('timestamp', datetime.now().isoformat()),
                'entity_id': trade.get('entity_id', 'nexus-alpha'),
                'action': trade.get('action'),  # 'buy' or 'sell'
                'asset': trade.get('asset', 'BTC'),
                'quantity': trade.get('quantity', 0),
                'entry_price': trade.get('entry_price', 0),
                'exit_price': trade.get('exit_price', None),
                'current_price': trade.get('current_price', trade.get('entry_price', 0)),
                'confidence': trade.get('confidence', 0.5),
                'strategy': trade.get('strategy', 'momentum'),
                'status': 'open',  # 'open' or 'closed'
                'pnl': 0.0,
                'pnl_pct': 0.0,
                'fees': trade.get('fees', 0),
                'reasoning': trade.get('reasoning', [])
            }
            
            # Calculate position value
            position_value = trade_record['quantity'] * trade_record['entry_price']
            
            # Deduct fees
            self.current_capital -= trade_record['fees']
            
            if trade_record['action'] == 'buy':
                # Opening a position
                self.current_capital -= position_value
                self.positions[trade_record['asset']] = trade_record
                
            elif trade_record['action'] == 'sell':
                # Closing a position
                if trade_record['asset'] in self.positions:
                    open_trade = self.positions[trade_record['asset']]
                    
                    # Calculate P&L
                    exit_value = trade_record['quantity'] * trade_record['current_price']
                    entry_value = open_trade['quantity'] * open_trade['entry_price']
                    
                    pnl = exit_value - entry_value - trade_record['fees'] - open_trade['fees']
                    pnl_pct = (pnl / entry_value) * 100
                    
                    # Update trade record
                    trade_record['exit_price'] = trade_record['current_price']
                    trade_record['pnl'] = pnl
                    trade_record['pnl_pct'] = pnl_pct
                    trade_record['status'] = 'closed'
                    
                    # Update capital
                    self.current_capital += exit_value
                    
                    # Remove from open positions
                    del self.positions[trade_record['asset']]
                    
                    # Update metrics
                    self.update_metrics_for_closed_trade(trade_record)
            
            # Add to trade history
            self.trades.append(trade_record)
            
            # Save trade history
            self.save_trade_history()
            
            # Calculate current metrics
            self.calculate_performance_metrics()
            
            logger.info(f"Trade recorded: {trade_record['action']} {trade_record['quantity']} {trade_record['asset']} @ {trade_record['entry_price']}")
            
            return trade_record
            
        except Exception as e:
            logger.error(f"Error recording trade: {e}")
            return {}
    
    def update_metrics_for_closed_trade(self, trade: Dict[str, Any]):
        """Update metrics when a trade is closed"""
        pnl = trade['pnl']
        
        self.metrics['total_trades'] += 1
        
        if pnl > 0:
            self.metrics['winning_trades'] += 1
            self.metrics['current_streak'] = max(1, self.metrics['current_streak'] + 1)
            self.metrics['max_win_streak'] = max(self.metrics['max_win_streak'], self.metrics['current_streak'])
        else:
            self.metrics['losing_trades'] += 1
            self.metrics['current_streak'] = min(-1, self.metrics['current_streak'] - 1)
            self.metrics['max_loss_streak'] = max(self.metrics['max_loss_streak'], abs(self.metrics['current_streak']))
        
        # Track best and worst trades
        self.metrics['best_trade'] = max(self.metrics['best_trade'], pnl)
        self.metrics['worst_trade'] = min(self.metrics['worst_trade'], pnl)
    
    def calculate_performance_metrics(self):
        """Calculate comprehensive performance metrics"""
        try:
            if not self.trades:
                return self.metrics
            
            # Filter closed trades
            closed_trades = [t for t in self.trades if t['status'] == 'closed']
            
            if not closed_trades:
                return self.metrics
            
            # Basic metrics
            total_pnl = sum(t['pnl'] for t in closed_trades)
            self.metrics['total_return'] = total_pnl
            self.metrics['total_return_pct'] = (total_pnl / self.initial_capital) * 100
            
            # Win rate
            winning_trades = [t for t in closed_trades if t['pnl'] > 0]
            losing_trades = [t for t in closed_trades if t['pnl'] <= 0]
            
            self.metrics['win_rate'] = len(winning_trades) / len(closed_trades) if closed_trades else 0
            
            # Average win/loss
            self.metrics['avg_win'] = np.mean([t['pnl'] for t in winning_trades]) if winning_trades else 0
            self.metrics['avg_loss'] = np.mean([t['pnl'] for t in losing_trades]) if losing_trades else 0
            
            # Profit factor
            total_wins = sum(t['pnl'] for t in winning_trades) if winning_trades else 0
            total_losses = abs(sum(t['pnl'] for t in losing_trades)) if losing_trades else 1
            self.metrics['profit_factor'] = total_wins / total_losses if total_losses > 0 else 0
            
            # Expectancy
            self.metrics['expectancy'] = (
                self.metrics['win_rate'] * self.metrics['avg_win'] - 
                (1 - self.metrics['win_rate']) * abs(self.metrics['avg_loss'])
            )
            
            # Risk-reward ratio
            if self.metrics['avg_loss'] != 0:
                self.metrics['risk_reward_ratio'] = abs(self.metrics['avg_win'] / self.metrics['avg_loss'])
            
            # Calculate returns for Sharpe/Sortino
            if len(closed_trades) > 1:
                returns = [t['pnl_pct'] for t in closed_trades]
                
                # Sharpe Ratio (assuming 0% risk-free rate)
                if np.std(returns) > 0:
                    self.metrics['sharpe_ratio'] = (np.mean(returns) / np.std(returns)) * np.sqrt(252)
                
                # Sortino Ratio (downside deviation)
                downside_returns = [r for r in returns if r < 0]
                if downside_returns and np.std(downside_returns) > 0:
                    self.metrics['sortino_ratio'] = (np.mean(returns) / np.std(downside_returns)) * np.sqrt(252)
            
            # Maximum Drawdown
            self.calculate_max_drawdown()
            
            # Calmar Ratio
            if self.metrics['max_drawdown_pct'] != 0:
                annual_return = self.metrics['total_return_pct'] * (365 / max(1, len(closed_trades)))
                self.metrics['calmar_ratio'] = annual_return / abs(self.metrics['max_drawdown_pct'])
            
            # Recovery Factor
            if self.metrics['max_drawdown'] != 0:
                self.metrics['recovery_factor'] = self.metrics['total_return'] / abs(self.metrics['max_drawdown'])
            
            return self.metrics
            
        except Exception as e:
            logger.error(f"Error calculating metrics: {e}")
            return self.metrics
    
    def calculate_max_drawdown(self):
        """Calculate maximum drawdown"""
        if not self.trades:
            return
        
        cumulative_pnl = []
        running_total = 0
        
        for trade in self.trades:
            if trade['status'] == 'closed':
                running_total += trade['pnl']
                cumulative_pnl.append(running_total)
        
        if not cumulative_pnl:
            return
        
        # Calculate drawdown
        peak = cumulative_pnl[0]
        max_dd = 0
        max_dd_pct = 0
        
        for value in cumulative_pnl:
            if value > peak:
                peak = value
            
            drawdown = peak - value
            drawdown_pct = (drawdown / (self.initial_capital + peak)) * 100 if peak > 0 else 0
            
            if drawdown > max_dd:
                max_dd = drawdown
                max_dd_pct = drawdown_pct
        
        self.metrics['max_drawdown'] = max_dd
        self.metrics['max_drawdown_pct'] = max_dd_pct
    
    def get_equity_curve(self) -> List[Dict[str, Any]]:
        """Generate equity curve data for visualization"""
        equity_curve = []
        running_capital = self.initial_capital
        
        for trade in self.trades:
            if trade['status'] == 'closed':
                running_capital += trade['pnl']
                equity_curve.append({
                    'timestamp': trade['timestamp'],
                    'capital': running_capital,
                    'pnl': trade['pnl'],
                    'total_return_pct': ((running_capital - self.initial_capital) / self.initial_capital) * 100
                })
        
        return equity_curve
    
    def get_trade_distribution(self) -> Dict[str, Any]:
        """Get distribution of trades by various factors"""
        if not self.trades:
            return {}
        
        closed_trades = [t for t in self.trades if t['status'] == 'closed']
        
        return {
            'by_asset': self._group_by_field(closed_trades, 'asset'),
            'by_strategy': self._group_by_field(closed_trades, 'strategy'),
            'by_entity': self._group_by_field(closed_trades, 'entity_id'),
            'by_profit': {
                'profitable': len([t for t in closed_trades if t['pnl'] > 0]),
                'unprofitable': len([t for t in closed_trades if t['pnl'] <= 0])
            },
            'pnl_histogram': self._create_pnl_histogram(closed_trades)
        }
    
    def _group_by_field(self, trades: List[Dict], field: str) -> Dict[str, int]:
        """Group trades by a specific field"""
        groups = {}
        for trade in trades:
            key = trade.get(field, 'unknown')
            groups[key] = groups.get(key, 0) + 1
        return groups
    
    def _create_pnl_histogram(self, trades: List[Dict]) -> List[Dict]:
        """Create P&L histogram data"""
        if not trades:
            return []
        
        pnls = [t['pnl'] for t in trades]
        
        # Create bins
        bins = np.linspace(min(pnls), max(pnls), 10)
        hist, edges = np.histogram(pnls, bins=bins)
        
        histogram = []
        for i in range(len(hist)):
            histogram.append({
                'range': f"${edges[i]:.0f} to ${edges[i+1]:.0f}",
                'count': int(hist[i])
            })
        
        return histogram
    
    def save_trade_history(self):
        """Save trade history to file"""
        try:
            history_file = Path("backend/trading_history.json")
            history_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(history_file, 'w') as f:
                json.dump({
                    'trades': self.trades,
                    'metrics': self.metrics,
                    'current_capital': self.current_capital,
                    'timestamp': datetime.now().isoformat()
                }, f, indent=2)
            
            logger.info(f"Trade history saved: {len(self.trades)} trades")
            
        except Exception as e:
            logger.error(f"Error saving trade history: {e}")
    
    def load_trade_history(self):
        """Load trade history from file"""
        try:
            history_file = Path("backend/trading_history.json")
            
            if history_file.exists():
                with open(history_file, 'r') as f:
                    data = json.load(f)
                    self.trades = data.get('trades', [])
                    self.metrics = data.get('metrics', self.metrics)
                    self.current_capital = data.get('current_capital', self.initial_capital)
                
                logger.info(f"Trade history loaded: {len(self.trades)} trades")
                
                # Rebuild open positions
                for trade in self.trades:
                    if trade['status'] == 'open':
                        self.positions[trade['asset']] = trade
                        
        except Exception as e:
            logger.error(f"Error loading trade history: {e}")
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary"""
        self.calculate_performance_metrics()
        
        return {
            'overview': {
                'initial_capital': self.initial_capital,
                'current_capital': self.current_capital,
                'total_return': self.metrics['total_return'],
                'total_return_pct': self.metrics['total_return_pct'],
                'total_trades': self.metrics['total_trades'],
                'open_positions': len(self.positions)
            },
            'metrics': self.metrics,
            'equity_curve': self.get_equity_curve(),
            'trade_distribution': self.get_trade_distribution(),
            'recent_trades': self.trades[-10:] if self.trades else [],
            'open_positions': list(self.positions.values()),
            'timestamp': datetime.now().isoformat()
        }
    
    def simulate_backtesting_results(self):
        """Generate realistic backtesting results for demo"""
        logger.info("Generating backtesting results for demonstration...")
        
        # Simulate 100 historical trades
        assets = ['BTC', 'ETH', 'SOL', 'AVAX', 'MATIC']
        strategies = ['momentum', 'mean_reversion', 'sentiment']
        entities = ['nexus-alpha', 'nexus-beta', 'nexus-gamma']
        
        base_date = datetime.now() - timedelta(days=90)
        
        for i in range(100):
            # Generate realistic trade
            asset = np.random.choice(assets)
            strategy = np.random.choice(strategies)
            entity = np.random.choice(entities)
            
            # Simulate entry
            entry_price = np.random.uniform(100, 50000)
            quantity = np.random.uniform(0.01, 1.0)
            
            # Simulate P&L (60% win rate)
            is_winner = np.random.random() < 0.6
            
            if is_winner:
                pnl_pct = np.random.uniform(0.5, 5.0)  # 0.5% to 5% gain
            else:
                pnl_pct = np.random.uniform(-3.0, -0.5)  # -3% to -0.5% loss
            
            exit_price = entry_price * (1 + pnl_pct / 100)
            
            trade = {
                'timestamp': (base_date + timedelta(hours=i*20)).isoformat(),
                'entity_id': entity,
                'action': 'buy',
                'asset': asset,
                'quantity': quantity,
                'entry_price': entry_price,
                'strategy': strategy,
                'confidence': np.random.uniform(0.6, 0.95)
            }
            
            # Record entry
            self.record_trade(trade)
            
            # Record exit
            exit_trade = {
                'timestamp': (base_date + timedelta(hours=i*20+10)).isoformat(),
                'entity_id': entity,
                'action': 'sell',
                'asset': asset,
                'quantity': quantity,
                'current_price': exit_price,
                'strategy': strategy
            }
            
            self.record_trade(exit_trade)
        
        logger.info(f"Generated {len(self.trades)} backtesting trades")
        logger.info(f"Performance: {self.metrics['total_return_pct']:.2f}% return, {self.metrics['win_rate']:.2f} win rate")

# Singleton instance
performance_tracker = TradingPerformanceTracker()

def get_performance_tracker():
    """Get the singleton performance tracker"""
    return performance_tracker
