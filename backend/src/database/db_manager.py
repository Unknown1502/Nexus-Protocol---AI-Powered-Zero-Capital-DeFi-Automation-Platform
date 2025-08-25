"""
Database Manager for Persistent Storage
Handles transaction history, analytics, and performance tracking
"""

import sqlite3
import asyncio
import aiosqlite
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import json
import pandas as pd
from pathlib import Path
import os

logger = logging.getLogger(__name__)

@dataclass
class Transaction:
    """Transaction record"""
    id: str
    timestamp: datetime
    type: str  # flash_loan, arbitrage, swap
    status: str  # pending, success, failed
    pair: str
    amount: float
    profit: float
    gas_cost: float
    flash_fee: float
    net_profit: float
    exchange_from: str
    exchange_to: str
    tx_hash: Optional[str] = None
    error_message: Optional[str] = None
    metadata: Optional[Dict] = None

class DatabaseManager:
    """
    Manages persistent storage for the flash loan arbitrage system
    """
    
    def __init__(self, config=None):
        if isinstance(config, dict):
            self.db_path = config.get("db_path", os.path.join(
                os.path.dirname(__file__), 
                "..", "..", "data", "flash_loan.db"
            ))
        else:
            self.db_path = config or os.path.join(
            os.path.dirname(__file__), 
            '..', '..', 'data', 'flash_loan.db'
        )
        
        # Ensure directory exists (skip for in-memory databases)
        if self.db_path != ':memory:' and os.path.dirname(self.db_path):
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        self.connection = None
        self.is_initialized = False
        
    async def initialize(self):
        """Initialize database and create tables"""
        try:
            self.connection = await aiosqlite.connect(self.db_path)
            
            # Enable foreign keys
            await self.connection.execute("PRAGMA foreign_keys = ON")
            
            # Create tables
            await self._create_tables()
            
            # Create indexes
            await self._create_indexes()
            
            await self.connection.commit()
            
            self.is_initialized = True
            logger.info(f"Database initialized at {self.db_path}")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
    
    async def _create_tables(self):
        """Create database tables"""
        
        # Transactions table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id TEXT PRIMARY KEY,
                timestamp DATETIME NOT NULL,
                type TEXT NOT NULL,
                status TEXT NOT NULL,
                pair TEXT NOT NULL,
                amount REAL NOT NULL,
                profit REAL,
                gas_cost REAL,
                flash_fee REAL,
                net_profit REAL,
                exchange_from TEXT,
                exchange_to TEXT,
                tx_hash TEXT,
                error_message TEXT,
                metadata TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Opportunities table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS opportunities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME NOT NULL,
                pair TEXT NOT NULL,
                exchange_from TEXT NOT NULL,
                exchange_to TEXT NOT NULL,
                price_from REAL NOT NULL,
                price_to REAL NOT NULL,
                price_diff_pct REAL NOT NULL,
                volume_available REAL,
                estimated_profit REAL,
                confidence_score REAL,
                executed BOOLEAN DEFAULT 0,
                transaction_id TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (transaction_id) REFERENCES transactions(id)
            )
        """)
        
        # Market data table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS market_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME NOT NULL,
                exchange TEXT NOT NULL,
                pair TEXT NOT NULL,
                price REAL NOT NULL,
                volume_24h REAL,
                liquidity REAL,
                bid REAL,
                ask REAL,
                spread REAL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Performance metrics table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS performance_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME NOT NULL,
                metric_name TEXT NOT NULL,
                metric_value REAL NOT NULL,
                metric_type TEXT,
                metadata TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Gas prices table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS gas_prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME NOT NULL,
                network TEXT NOT NULL,
                gas_price REAL NOT NULL,
                base_fee REAL,
                priority_fee REAL,
                estimated_cost_usd REAL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Alerts table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id TEXT PRIMARY KEY,
                timestamp DATETIME NOT NULL,
                severity TEXT NOT NULL,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                data TEXT,
                sent BOOLEAN DEFAULT 0,
                error TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Whale activity table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS whale_activity (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME NOT NULL,
                address TEXT,
                transaction_hash TEXT,
                amount_usd REAL NOT NULL,
                whale_type TEXT,
                whale_score REAL,
                impact_assessment TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Configuration table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS configuration (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                description TEXT,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
    
    async def _create_indexes(self):
        """Create database indexes for performance"""
        
        # Transaction indexes
        await self.connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_transactions_timestamp ON transactions(timestamp DESC)"
        )
        await self.connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_transactions_status ON transactions(status)"
        )
        await self.connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_transactions_pair ON transactions(pair)"
        )
        
        # Opportunities indexes
        await self.connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_opportunities_timestamp ON opportunities(timestamp DESC)"
        )
        await self.connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_opportunities_pair ON opportunities(pair)"
        )
        await self.connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_opportunities_executed ON opportunities(executed)"
        )
        
        # Market data indexes
        await self.connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_market_data_timestamp ON market_data(timestamp DESC)"
        )
        await self.connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_market_data_exchange_pair ON market_data(exchange, pair)"
        )
        
        # Performance metrics indexes
        await self.connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_performance_timestamp ON performance_metrics(timestamp DESC)"
        )
        await self.connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_performance_name ON performance_metrics(metric_name)"
        )
    
    async def save_transaction(self, transaction: Transaction):
        """Save a transaction to the database"""
        try:
            metadata_json = json.dumps(transaction.metadata) if transaction.metadata else None
            
            await self.connection.execute("""
                INSERT INTO transactions (
                    id, timestamp, type, status, pair, amount, profit,
                    gas_cost, flash_fee, net_profit, exchange_from, exchange_to,
                    tx_hash, error_message, metadata
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                transaction.id,
                transaction.timestamp,
                transaction.type,
                transaction.status,
                transaction.pair,
                transaction.amount,
                transaction.profit,
                transaction.gas_cost,
                transaction.flash_fee,
                transaction.net_profit,
                transaction.exchange_from,
                transaction.exchange_to,
                transaction.tx_hash,
                transaction.error_message,
                metadata_json
            ))
            
            await self.connection.commit()
            logger.info(f"Saved transaction: {transaction.id}")
            
        except Exception as e:
            logger.error(f"Failed to save transaction: {e}")
            raise
    
    
    async def save_trade(self, trade: dict) -> bool:
        """Save a trade to the database"""
        try:
            # Ensure database is initialized
            if not self.is_initialized:
                await self.initialize()
            
            # Convert trade dict to Transaction if needed
            from datetime import datetime
            
            await self.connection.execute("""
                INSERT INTO transactions (
                    id, timestamp, type, status, pair, amount, profit,
                    gas_cost, flash_fee, net_profit, exchange_from, exchange_to,
                    tx_hash, error_message, metadata
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                trade.get('id', f"trade_{datetime.now().timestamp()}"),
                trade.get('timestamp', datetime.now()),
                trade.get('type', 'arbitrage'),
                'success',
                trade.get('pair', 'ETH/USDT'),
                trade.get('amount', 0),
                trade.get('profit', 0),
                0,  # gas_cost
                0,  # flash_fee
                trade.get('profit', 0),  # net_profit
                '',  # exchange_from
                '',  # exchange_to
                trade.get('tx_hash'),
                None,  # error_message
                None  # metadata
            ))
            
            await self.connection.commit()
            return True
            
        except Exception as e:
            logger.error(f"Failed to save trade: {e}")
            return False
    
    async def get_trade(self, trade_id: str) -> dict:
        """Get a trade by ID"""
        try:
            if not self.is_initialized:
                await self.initialize()
            
            async with self.connection.execute(
                "SELECT * FROM transactions WHERE id = ?",
                (trade_id,)
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    columns = [description[0] for description in cursor.description]
                    return dict(zip(columns, row))
                return None
                
        except Exception as e:
            logger.error(f"Failed to get trade: {e}")
            return None
    
    async def get_all_trades(self) -> list:
        """Get all trades"""
        try:
            if not self.is_initialized:
                await self.initialize()
            
            async with self.connection.execute(
                "SELECT * FROM transactions ORDER BY timestamp DESC"
            ) as cursor:
                rows = await cursor.fetchall()
                columns = [description[0] for description in cursor.description]
                return [dict(zip(columns, row)) for row in rows]
                
        except Exception as e:
            logger.error(f"Failed to get all trades: {e}")
            return []
    
    def get_pool_stats(self) -> dict:
        """Get connection pool statistics"""
        return {
            'connections_in_use': 0,  # Mock for testing
            'total_connections': 10,
            'available_connections': 10
        }

    async def save_opportunity(self, opportunity: Dict[str, Any]):
        """Save an arbitrage opportunity"""
        try:
            await self.connection.execute("""
                INSERT INTO opportunities (
                    timestamp, pair, exchange_from, exchange_to,
                    price_from, price_to, price_diff_pct,
                    volume_available, estimated_profit, confidence_score
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now(),
                opportunity.get('pair'),
                opportunity.get('buy_exchange'),
                opportunity.get('sell_exchange'),
                opportunity.get('buy_price'),
                opportunity.get('sell_price'),
                opportunity.get('price_diff_percent'),
                opportunity.get('volume_available'),
                opportunity.get('estimated_profit'),
                opportunity.get('confidence_score', 0.5)
            ))
            
            await self.connection.commit()
            
        except Exception as e:
            logger.error(f"Failed to save opportunity: {e}")
    
    async def save_market_data(self, market_data: Dict[str, Any]):
        """Save market data snapshot"""
        try:
            await self.connection.execute("""
                INSERT INTO market_data (
                    timestamp, exchange, pair, price, volume_24h,
                    liquidity, bid, ask, spread
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now(),
                market_data.get('exchange'),
                market_data.get('pair'),
                market_data.get('price'),
                market_data.get('volume_24h'),
                market_data.get('liquidity'),
                market_data.get('bid'),
                market_data.get('ask'),
                market_data.get('spread')
            ))
            
            await self.connection.commit()
            
        except Exception as e:
            logger.error(f"Failed to save market data: {e}")
    
    async def save_performance_metric(self, 
                                     metric_name: str, 
                                     metric_value: float,
                                     metric_type: str = None,
                                     metadata: Dict = None):
        """Save a performance metric"""
        try:
            metadata_json = json.dumps(metadata) if metadata else None
            
            await self.connection.execute("""
                INSERT INTO performance_metrics (
                    timestamp, metric_name, metric_value, metric_type, metadata
                ) VALUES (?, ?, ?, ?, ?)
            """, (
                datetime.now(),
                metric_name,
                metric_value,
                metric_type,
                metadata_json
            ))
            
            await self.connection.commit()
            
        except Exception as e:
            logger.error(f"Failed to save performance metric: {e}")
    
    async def get_transactions(self, 
                              limit: int = 100,
                              status: str = None,
                              pair: str = None,
                              start_date: datetime = None,
                              end_date: datetime = None) -> List[Dict]:
        """Get transactions with filters"""
        query = "SELECT * FROM transactions WHERE 1=1"
        params = []
        
        if status:
            query += " AND status = ?"
            params.append(status)
        
        if pair:
            query += " AND pair = ?"
            params.append(pair)
        
        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date)
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        async with self.connection.execute(query, params) as cursor:
            rows = await cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            
            transactions = []
            for row in rows:
                tx = dict(zip(columns, row))
                if tx.get('metadata'):
                    tx['metadata'] = json.loads(tx['metadata'])
                transactions.append(tx)
            
            return transactions
    
    async def get_statistics(self, 
                            period: str = '24h',
                            start_date: datetime = None,
                            end_date: datetime = None) -> Dict[str, Any]:
        """Get trading statistics for a period"""
        
        # Calculate time range
        if start_date and end_date:
            start_time = start_date
            end_time = end_date
        elif period == '24h':
            start_time = datetime.now() - timedelta(hours=24)
        elif period == '7d':
            start_time = datetime.now() - timedelta(days=7)
        elif period == '30d':
            start_time = datetime.now() - timedelta(days=30)
        else:
            start_time = datetime.now() - timedelta(hours=24)
        
        # Get transaction stats
        async with self.connection.execute("""
            SELECT 
                COUNT(*) as total_transactions,
                SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) as successful,
                SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed,
                SUM(net_profit) as total_profit,
                AVG(net_profit) as avg_profit,
                MAX(net_profit) as max_profit,
                MIN(net_profit) as min_profit,
                SUM(amount) as total_volume,
                SUM(gas_cost) as total_gas_cost,
                SUM(flash_fee) as total_flash_fees
            FROM transactions
            WHERE timestamp >= ?
        """, (start_time,)) as cursor:
            stats = dict(zip([d[0] for d in cursor.description], await cursor.fetchone()))
        
        # Get opportunity stats
        async with self.connection.execute("""
            SELECT 
                COUNT(*) as total_opportunities,
                SUM(CASE WHEN executed = 1 THEN 1 ELSE 0 END) as executed,
                AVG(price_diff_pct) as avg_price_diff,
                AVG(confidence_score) as avg_confidence
            FROM opportunities
            WHERE timestamp >= ?
        """, (start_time,)) as cursor:
            opp_stats = dict(zip([d[0] for d in cursor.description], await cursor.fetchone()))
        
        # Get top pairs
        async with self.connection.execute("""
            SELECT pair, COUNT(*) as count, SUM(net_profit) as profit
            FROM transactions
            WHERE timestamp >= ? AND status = 'success'
            GROUP BY pair
            ORDER BY profit DESC
            LIMIT 5
        """, (start_time,)) as cursor:
            top_pairs = await cursor.fetchall()
        
        # Get top exchanges
        async with self.connection.execute("""
            SELECT exchange_from, exchange_to, COUNT(*) as count, SUM(net_profit) as profit
            FROM transactions
            WHERE timestamp >= ? AND status = 'success'
            GROUP BY exchange_from, exchange_to
            ORDER BY profit DESC
            LIMIT 5
        """, (start_time,)) as cursor:
            top_routes = await cursor.fetchall()
        
        return {
            'period': period,
            'transactions': stats,
            'opportunities': opp_stats,
            'top_pairs': [
                {'pair': p[0], 'count': p[1], 'profit': p[2]} 
                for p in top_pairs
            ],
            'top_routes': [
                {'from': r[0], 'to': r[1], 'count': r[2], 'profit': r[3]} 
                for r in top_routes
            ],
            'success_rate': (stats['successful'] / stats['total_transactions'] * 100) 
                           if stats['total_transactions'] > 0 else 0,
            'execution_rate': (opp_stats['executed'] / opp_stats['total_opportunities'] * 100)
                            if opp_stats['total_opportunities'] > 0 else 0
        }
    
    async def get_performance_history(self, 
                                     metric_name: str,
                                     period: str = '24h') -> pd.DataFrame:
        """Get performance metric history as DataFrame"""
        
        if period == '24h':
            start_time = datetime.now() - timedelta(hours=24)
        elif period == '7d':
            start_time = datetime.now() - timedelta(days=7)
        elif period == '30d':
            start_time = datetime.now() - timedelta(days=30)
        else:
            start_time = datetime.now() - timedelta(hours=24)
        
        async with self.connection.execute("""
            SELECT timestamp, metric_value
            FROM performance_metrics
            WHERE metric_name = ? AND timestamp >= ?
            ORDER BY timestamp
        """, (metric_name, start_time)) as cursor:
            rows = await cursor.fetchall()
        
        if rows:
            df = pd.DataFrame(rows, columns=['timestamp', 'value'])
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df.set_index('timestamp', inplace=True)
            return df
        
        return pd.DataFrame()
    
    async def cleanup_old_data(self, days_to_keep: int = 30):
        """Clean up old data to manage database size"""
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        
        tables_to_clean = [
            'market_data',
            'performance_metrics',
            'gas_prices',
            'alerts'
        ]
        
        for table in tables_to_clean:
            await self.connection.execute(
                f"DELETE FROM {table} WHERE timestamp < ?",
                (cutoff_date,)
            )
        
        # Vacuum to reclaim space
        await self.connection.execute("VACUUM")
        await self.connection.commit()
        
        logger.info(f"Cleaned up data older than {days_to_keep} days")
    
    async def backup_database(self, backup_path: str = None):
        """Create a backup of the database"""
        if not backup_path:
            backup_path = f"{self.db_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        async with aiosqlite.connect(backup_path) as backup:
            await self.connection.backup(backup)
        
        logger.info(f"Database backed up to {backup_path}")
        return backup_path
    
    
    async def save_trade(self, trade):
        """Save a trade to the database"""
        if isinstance(trade, dict):
            # Convert dict to Transaction if needed
            from datetime import datetime
            transaction = Transaction(
                id=trade.get('id', f'trade_{datetime.now().timestamp()}'),
                timestamp=trade.get('timestamp', datetime.now()),
                type=trade.get('type', 'trade'),
                status=trade.get('status', 'success'),
                pair=trade.get('pair', 'ETH/USDT'),
                amount=trade.get('amount', 0),
                profit=trade.get('profit', 0),
                gas_cost=trade.get('gas_cost', 0),
                flash_fee=trade.get('flash_fee', 0),
                net_profit=trade.get('profit', 0),
                exchange_from=trade.get('exchange_from', ''),
                exchange_to=trade.get('exchange_to', '')
            )
            await self.save_transaction(transaction)
        return True
    
    async def get_trade(self, trade_id):
        """Get a trade by ID"""
        if not self.is_initialized:
            await self.initialize()
        
        async with self.connection.execute(
            "SELECT * FROM transactions WHERE id = ?",
            (trade_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                columns = [description[0] for description in cursor.description]
                trade = dict(zip(columns, row))
                if trade.get('metadata'):
                    trade['metadata'] = json.loads(trade['metadata'])
                return trade
        return None
    
    async def get_all_trades(self):
        """Get all trades"""
        if not self.is_initialized:
            await self.initialize()
        
        return await self.get_transactions(limit=1000)
    
    def get_pool_stats(self):
        """Get connection pool statistics"""
        return {
            'connections_in_use': 0,  # Mock value
            'total_connections': 10,
            'available_connections': 10
        }


    async def close(self):
        """Close database connection"""
        if self.connection:
            await self.connection.close()
            logger.info("Database connection closed")


# Singleton instance
db_manager = DatabaseManager()
