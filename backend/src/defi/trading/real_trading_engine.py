"""
Real Trading Engine with Paper Trading and Simulated Order Execution
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field, asdict
from enum import Enum
import numpy as np
import json
import uuid
from collections import deque

logger = logging.getLogger(__name__)

class OrderType(Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP_LOSS = "stop_loss"
    TAKE_PROFIT = "take_profit"
    TRAILING_STOP = "trailing_stop"

class OrderStatus(Enum):
    PENDING = "pending"
    OPEN = "open"
    PARTIALLY_FILLED = "partially_filled"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"

class PositionStatus(Enum):
    OPEN = "open"
    CLOSED = "closed"
    LIQUIDATED = "liquidated"

@dataclass
class Order:
    """Represents a trading order"""
    order_id: str
    symbol: str
    side: str  # 'buy' or 'sell'
    order_type: OrderType
    quantity: float
    price: Optional[float]  # For limit orders
    stop_price: Optional[float]  # For stop orders
    status: OrderStatus
    created_at: datetime
    filled_at: Optional[datetime] = None
    filled_quantity: float = 0.0
    filled_price: float = 0.0
    commission: float = 0.0
    slippage: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class Position:
    """Represents an open position"""
    position_id: str
    symbol: str
    side: str
    quantity: float
    entry_price: float
    current_price: float
    opened_at: datetime
    closed_at: Optional[datetime] = None
    status: PositionStatus = PositionStatus.OPEN
    unrealized_pnl: float = 0.0
    realized_pnl: float = 0.0
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    trailing_stop_distance: Optional[float] = None
    highest_price: float = 0.0  # For trailing stop
    lowest_price: float = float('inf')  # For trailing stop

@dataclass
class Trade:
    """Represents a completed trade"""
    trade_id: str
    order_id: str
    symbol: str
    side: str
    quantity: float
    price: float
    commission: float
    timestamp: datetime
    pnl: float = 0.0

class RealTradingEngine:
    """
    Real trading engine with paper trading and order management
    """
    
    def __init__(self, initial_balance: float = 100000.0, leverage: float = 1.0):
        # Account settings
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.leverage = leverage
        self.equity = initial_balance
        
        # Trading settings
        self.commission_rate = 0.001  # 0.1% per trade
        self.slippage_model = 'realistic'  # 'none', 'fixed', 'realistic'
        self.max_slippage = 0.002  # 0.2% max slippage
        
        # Order management
        self.orders: Dict[str, Order] = {}
        self.pending_orders: List[Order] = []
        self.order_history: List[Order] = []
        
        # Position management
        self.positions: Dict[str, Position] = {}
        self.position_history: List[Position] = []
        
        # Trade history
        self.trades: List[Trade] = []
        
        # Risk management
        self.max_position_size = 0.1  # 10% of equity per position
        self.max_positions = 10
        self.daily_loss_limit = 0.05  # 5% daily loss limit
        self.margin_call_level = 0.25  # 25% margin level
        
        # Performance tracking
        self.daily_pnl = 0.0
        self.total_pnl = 0.0
        self.win_rate = 0.0
        self.profit_factor = 1.0
        self.sharpe_ratio = 0.0
        self.max_drawdown = 0.0
        self.peak_equity = initial_balance
        
        # Market data cache
        self.current_prices: Dict[str, float] = {}
        self.order_books: Dict[str, Dict] = {}
        
        # Performance history
        self.equity_curve: List[Tuple[datetime, float]] = [(datetime.now(), initial_balance)]
        self.daily_returns: deque = deque(maxlen=252)  # One year of daily returns
        
    async def initialize(self):
        """Initialize the trading engine"""
        logger.info("💰 Initializing Real Trading Engine...")
        logger.info(f"Initial Balance: ${self.initial_balance:,.2f}")
        logger.info(f"Leverage: {self.leverage}x")
        logger.info("✅ Trading Engine ready for paper trading")
    
    async def place_order(self, symbol: str, side: str, quantity: float,
                          order_type: OrderType = OrderType.MARKET,
                          price: Optional[float] = None,
                          stop_price: Optional[float] = None,
                          metadata: Dict[str, Any] = None) -> Order:
        """
        Place a new order
        """
        try:
            # Validate order
            validation = await self._validate_order(symbol, side, quantity, order_type, price)
            if not validation['valid']:
                logger.error(f"Order validation failed: {validation['reason']}")
                return None
            
            # Create order
            order = Order(
                order_id=str(uuid.uuid4()),
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
                stop_price=stop_price,
                status=OrderStatus.PENDING,
                created_at=datetime.now(),
                metadata=metadata or {}
            )
            
            # Add to order management
            self.orders[order.order_id] = order
            
            # Execute based on order type
            if order_type == OrderType.MARKET:
                await self._execute_market_order(order)
            elif order_type == OrderType.LIMIT:
                await self._add_limit_order(order)
            elif order_type in [OrderType.STOP_LOSS, OrderType.TAKE_PROFIT]:
                await self._add_stop_order(order)
            
            logger.info(f"📝 Order placed: {order.order_id} - {side} {quantity} {symbol} @ {order_type.value}")
            
            return order
            
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return None
    
    async def _validate_order(self, symbol: str, side: str, quantity: float,
                             order_type: OrderType, price: Optional[float]) -> Dict[str, Any]:
        """
        Validate order before placement
        """
        validation = {'valid': True, 'reason': ''}
        
        # Check balance
        if symbol not in self.current_prices:
            validation['valid'] = False
            validation['reason'] = f"No price data for {symbol}"
            return validation
        
        current_price = self.current_prices[symbol]
        order_value = quantity * (price or current_price)
        required_margin = order_value / self.leverage
        
        if required_margin > self.balance * self.max_position_size:
            validation['valid'] = False
            validation['reason'] = f"Order size exceeds maximum position size (${required_margin:.2f} > ${self.balance * self.max_position_size:.2f})"
            return validation
        
        if required_margin > self.balance:
            validation['valid'] = False
            validation['reason'] = f"Insufficient balance (required: ${required_margin:.2f}, available: ${self.balance:.2f})"
            return validation
        
        # Check position limits
        if len(self.positions) >= self.max_positions:
            validation['valid'] = False
            validation['reason'] = f"Maximum number of positions reached ({self.max_positions})"
            return validation
        
        # Check daily loss limit
        if self.daily_pnl < -self.initial_balance * self.daily_loss_limit:
            validation['valid'] = False
            validation['reason'] = f"Daily loss limit reached (${self.daily_pnl:.2f})"
            return validation
        
        return validation
    
    async def _execute_market_order(self, order: Order):
        """
        Execute a market order immediately
        """
        try:
            # Get current market price
            if order.symbol not in self.current_prices:
                order.status = OrderStatus.REJECTED
                logger.error(f"No price data for {order.symbol}")
                return
            
            market_price = self.current_prices[order.symbol]
            
            # Apply slippage
            slippage = await self._calculate_slippage(order.symbol, order.quantity, order.side)
            if order.side == 'buy':
                execution_price = market_price * (1 + slippage)
            else:
                execution_price = market_price * (1 - slippage)
            
            # Calculate commission
            commission = order.quantity * execution_price * self.commission_rate
            
            # Update order
            order.status = OrderStatus.FILLED
            order.filled_at = datetime.now()
            order.filled_quantity = order.quantity
            order.filled_price = execution_price
            order.commission = commission
            order.slippage = slippage
            
            # Update balance
            if order.side == 'buy':
                self.balance -= (order.quantity * execution_price + commission)
            else:
                self.balance += (order.quantity * execution_price - commission)
            
            # Create or update position
            await self._update_position(order)
            
            # Record trade
            trade = Trade(
                trade_id=str(uuid.uuid4()),
                order_id=order.order_id,
                symbol=order.symbol,
                side=order.side,
                quantity=order.quantity,
                price=execution_price,
                commission=commission,
                timestamp=datetime.now()
            )
            self.trades.append(trade)
            
            # Update order history
            self.order_history.append(order)
            
            logger.info(f"✅ Market order executed: {order.side} {order.quantity} {order.symbol} @ ${execution_price:.2f}")
            
        except Exception as e:
            logger.error(f"Error executing market order: {e}")
            order.status = OrderStatus.REJECTED
    
    async def _add_limit_order(self, order: Order):
        """
        Add limit order to pending orders
        """
        order.status = OrderStatus.OPEN
        self.pending_orders.append(order)
        logger.info(f"📋 Limit order added: {order.side} {order.quantity} {order.symbol} @ ${order.price:.2f}")
    
    async def _add_stop_order(self, order: Order):
        """
        Add stop order to pending orders
        """
        order.status = OrderStatus.OPEN
        self.pending_orders.append(order)
        logger.info(f"🛑 Stop order added: {order.order_type.value} {order.quantity} {order.symbol} @ ${order.stop_price:.2f}")
    
    async def _update_position(self, order: Order):
        """
        Update or create position based on filled order
        """
        try:
            position_key = f"{order.symbol}_{order.side}"
            
            if order.side == 'buy':
                # Opening or adding to long position
                if position_key in self.positions:
                    # Add to existing position
                    position = self.positions[position_key]
                    total_value = (position.quantity * position.entry_price) + (order.filled_quantity * order.filled_price)
                    position.quantity += order.filled_quantity
                    position.entry_price = total_value / position.quantity
                else:
                    # Create new position
                    position = Position(
                        position_id=str(uuid.uuid4()),
                        symbol=order.symbol,
                        side='long',
                        quantity=order.filled_quantity,
                        entry_price=order.filled_price,
                        current_price=order.filled_price,
                        opened_at=datetime.now(),
                        highest_price=order.filled_price,
                        lowest_price=order.filled_price
                    )
                    self.positions[position_key] = position
            
            else:  # sell
                # Check if closing long position
                long_key = f"{order.symbol}_buy"
                if long_key in self.positions:
                    position = self.positions[long_key]
                    
                    if order.filled_quantity >= position.quantity:
                        # Close entire position
                        position.closed_at = datetime.now()
                        position.status = PositionStatus.CLOSED
                        position.realized_pnl = (order.filled_price - position.entry_price) * position.quantity - order.commission
                        
                        # Update total PnL
                        self.total_pnl += position.realized_pnl
                        self.daily_pnl += position.realized_pnl
                        
                        # Move to history
                        self.position_history.append(position)
                        del self.positions[long_key]
                        
                        logger.info(f"💰 Position closed: {position.symbol} PnL: ${position.realized_pnl:.2f}")
                    else:
                        # Partial close
                        realized_pnl = (order.filled_price - position.entry_price) * order.filled_quantity - order.commission
                        position.quantity -= order.filled_quantity
                        position.realized_pnl += realized_pnl
                        
                        self.total_pnl += realized_pnl
                        self.daily_pnl += realized_pnl
                else:
                    # Opening short position
                    position = Position(
                        position_id=str(uuid.uuid4()),
                        symbol=order.symbol,
                        side='short',
                        quantity=order.filled_quantity,
                        entry_price=order.filled_price,
                        current_price=order.filled_price,
                        opened_at=datetime.now(),
                        highest_price=order.filled_price,
                        lowest_price=order.filled_price
                    )
                    self.positions[f"{order.symbol}_sell"] = position
            
        except Exception as e:
            logger.error(f"Error updating position: {e}")
    
    async def update_market_data(self, symbol: str, price: float, order_book: Optional[Dict] = None):
        """
        Update market data for the trading engine
        """
        self.current_prices[symbol] = price
        
        if order_book:
            self.order_books[symbol] = order_book
        
        # Update position values
        await self._update_position_values(symbol, price)
        
        # Check pending orders
        await self._check_pending_orders(symbol, price)
        
        # Check stop losses and take profits
        await self._check_risk_orders(symbol, price)
        
        # Update equity
        await self._update_equity()
    
    async def _update_position_values(self, symbol: str, price: float):
        """
        Update unrealized PnL for positions
        """
        for key, position in self.positions.items():
            if position.symbol == symbol:
                position.current_price = price
                
                # Update highest/lowest for trailing stops
                position.highest_price = max(position.highest_price, price)
                position.lowest_price = min(position.lowest_price, price)
                
                # Calculate unrealized PnL
                if position.side == 'long':
                    position.unrealized_pnl = (price - position.entry_price) * position.quantity
                else:  # short
                    position.unrealized_pnl = (position.entry_price - price) * position.quantity
    
    async def _check_pending_orders(self, symbol: str, price: float):
        """
        Check if any pending orders should be executed
        """
        orders_to_execute = []
        
        for order in self.pending_orders[:]:
            if order.symbol != symbol or order.status != OrderStatus.OPEN:
                continue
            
            should_execute = False
            
            if order.order_type == OrderType.LIMIT:
                if order.side == 'buy' and price <= order.price:
                    should_execute = True
                elif order.side == 'sell' and price >= order.price:
                    should_execute = True
            
            elif order.order_type == OrderType.STOP_LOSS:
                if order.side == 'sell' and price <= order.stop_price:
                    should_execute = True
                elif order.side == 'buy' and price >= order.stop_price:
                    should_execute = True
            
            if should_execute:
                orders_to_execute.append(order)
                self.pending_orders.remove(order)
        
        # Execute triggered orders
        for order in orders_to_execute:
            order.order_type = OrderType.MARKET  # Convert to market order
            await self._execute_market_order(order)
    
    async def _check_risk_orders(self, symbol: str, price: float):
        """
        Check stop loss and take profit levels
        """
        for key, position in list(self.positions.items()):
            if position.symbol != symbol:
                continue
            
            should_close = False
            close_reason = ""
            
            # Check stop loss
            if position.stop_loss:
                if position.side == 'long' and price <= position.stop_loss:
                    should_close = True
                    close_reason = "Stop Loss"
                elif position.side == 'short' and price >= position.stop_loss:
                    should_close = True
                    close_reason = "Stop Loss"
            
            # Check take profit
            if position.take_profit and not should_close:
                if position.side == 'long' and price >= position.take_profit:
                    should_close = True
                    close_reason = "Take Profit"
                elif position.side == 'short' and price <= position.take_profit:
                    should_close = True
                    close_reason = "Take Profit"
            
            # Check trailing stop
            if position.trailing_stop_distance and not should_close:
                if position.side == 'long':
                    trailing_stop = position.highest_price - position.trailing_stop_distance
                    if price <= trailing_stop:
                        should_close = True
                        close_reason = "Trailing Stop"
                else:  # short
                    trailing_stop = position.lowest_price + position.trailing_stop_distance
                    if price >= trailing_stop:
                        should_close = True
                        close_reason = "Trailing Stop"
            
            if should_close:
                # Close position
                close_side = 'sell' if position.side == 'long' else 'buy'
                order = await self.place_order(
                    symbol=position.symbol,
                    side=close_side,
                    quantity=position.quantity,
                    order_type=OrderType.MARKET,
                    metadata={'reason': close_reason}
                )
                logger.info(f"🛑 Position closed by {close_reason}: {position.symbol}")
    
    async def _calculate_slippage(self, symbol: str, quantity: float, side: str) -> float:
        """
        Calculate realistic slippage based on order size and market conditions
        """
        if self.slippage_model == 'none':
            return 0.0
        
        elif self.slippage_model == 'fixed':
            return 0.001  # 0.1% fixed slippage
        
        elif self.slippage_model == 'realistic':
            # Base slippage
            base_slippage = 0.0005  # 0.05%
            
            # Size impact (larger orders have more slippage)
            if symbol in self.order_books:
                order_book = self.order_books[symbol]
                
                if side == 'buy':
                    available_liquidity = sum(ask[1] for ask in order_book.get('asks', [])[:5])
                else:
                    available_liquidity = sum(bid[1] for bid in order_book.get('bids', [])[:5])
                
                if available_liquidity > 0:
                    size_impact = min(quantity / available_liquidity * 0.01, 0.005)
                else:
                    size_impact = 0.002
            else:
                size_impact = 0.001
            
            # Random component (market microstructure)
            random_component = np.random.uniform(-0.0002, 0.0002)
            
            # Total slippage
            total_slippage = base_slippage + size_impact + random_component
            
            return min(max(total_slippage, 0), self.max_slippage)
        
        return 0.001
    
    async def _update_equity(self):
        """
        Update account equity
        """
        # Calculate total unrealized PnL
        unrealized_pnl = sum(pos.unrealized_pnl for pos in self.positions.values())
        
        # Update equity
        self.equity = self.balance + unrealized_pnl
        
        # Track equity curve
        self.equity_curve.append((datetime.now(), self.equity))
        
        # Update drawdown
        if self.equity > self.peak_equity:
            self.peak_equity = self.equity
        
        drawdown = (self.peak_equity - self.equity) / self.peak_equity if self.peak_equity > 0 else 0
        self.max_drawdown = max(self.max_drawdown, drawdown)
        
        # Check margin call
        margin_level = self.equity / self.initial_balance
        if margin_level < self.margin_call_level:
            logger.warning(f"⚠️ MARGIN CALL: Equity ${self.equity:.2f}, Margin Level {margin_level:.2%}")
            await self._handle_margin_call()
    
    async def _handle_margin_call(self):
        """
        Handle margin call by closing positions
        """
        logger.warning("🚨 Executing margin call - closing all positions")
        
        for position_key in list(self.positions.keys()):
            position = self.positions[position_key]
            close_side = 'sell' if position.side == 'long' else 'buy'
            
            await self.place_order(
                symbol=position.symbol,
                side=close_side,
                quantity=position.quantity,
                order_type=OrderType.MARKET,
                metadata={'reason': 'Margin Call'}
            )
    
    async def set_stop_loss(self, position_id: str, stop_price: float):
        """
        Set stop loss for a position
        """
        for position in self.positions.values():
            if position.position_id == position_id:
                position.stop_loss = stop_price
                logger.info(f"Stop loss set for {position.symbol}: ${stop_price:.2f}")
                return True
        return False
    
    async def set_take_profit(self, position_id: str, target_price: float):
        """
        Set take profit for a position
        """
        for position in self.positions.values():
            if position.position_id == position_id:
                position.take_profit = target_price
                logger.info(f"Take profit set for {position.symbol}: ${target_price:.2f}")
                return True
        return False
    
    async def set_trailing_stop(self, position_id: str, distance: float):
        """
        Set trailing stop for a position
        """
        for position in self.positions.values():
            if position.position_id == position_id:
                position.trailing_stop_distance = distance
                logger.info(f"Trailing stop set for {position.symbol}: ${distance:.2f}")
                return True
        return False
    
    def get_account_status(self) -> Dict[str, Any]:
        """
        Get current account status
        """
        # Calculate performance metrics
        winning_trades = [t for t in self.trades if t.pnl > 0]
        losing_trades = [t for t in self.trades if t.pnl < 0]
        
        if len(self.trades) > 0:
            self.win_rate = len(winning_trades) / len(self.trades)
        
        if losing_trades:
            gross_profit = sum(t.pnl for t in winning_trades)
            gross_loss = abs(sum(t.pnl for t in losing_trades))
            self.profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
        
        # Calculate Sharpe ratio
        if len(self.daily_returns) > 1:
            returns_array = np.array(list(self.daily_returns))
            self.sharpe_ratio = np.mean(returns_array) / np.std(returns_array) * np.sqrt(252) if np.std(returns_array) > 0 else 0
        
        return {
            'balance': self.balance,
            'equity': self.equity,
            'initial_balance': self.initial_balance,
            'total_pnl': self.total_pnl,
            'daily_pnl': self.daily_pnl,
            'unrealized_pnl': sum(pos.unrealized_pnl for pos in self.positions.values()),
            'margin_used': sum(pos.quantity * pos.entry_price / self.leverage for pos in self.positions.values()),
            'margin_level': self.equity / self.initial_balance,
            'open_positions': len(self.positions),
            'total_trades': len(self.trades),
            'win_rate': self.win_rate,
            'profit_factor': self.profit_factor,
            'sharpe_ratio': self.sharpe_ratio,
            'max_drawdown': self.max_drawdown,
            'return_pct': ((self.equity - self.initial_balance) / self.initial_balance) * 100
        }
    
    def get_positions(self) -> List[Dict[str, Any]]:
        """
        Get all open positions
        """
        return [asdict(pos) for pos in self.positions.values()]
    
    def get_orders(self) -> List[Dict[str, Any]]:
        """
        Get all orders
        """
        all_orders = list(self.orders.values()) + self.order_history
        return [asdict(order) for order in all_orders]
    
    def get_trades(self) -> List[Dict[str, Any]]:
        """
        Get trade history
        """
        return [asdict(trade) for trade in self.trades]
    
    async def reset_daily_metrics(self):
        """
        Reset daily metrics (call at start of trading day)
        """
        self.daily_pnl = 0.0
        
        # Add daily return
        if len(self.equity_curve) > 1:
            yesterday_equity = self.equity_curve[-2][1]
            daily_return = (self.equity - yesterday_equity) / yesterday_equity if yesterday_equity > 0 else 0
            self.daily_returns.append(daily_return)
        
        logger.info("📅 Daily metrics reset")
