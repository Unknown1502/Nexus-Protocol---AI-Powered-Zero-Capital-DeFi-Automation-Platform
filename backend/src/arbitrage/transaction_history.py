"""
Transaction History Tracking System
Comprehensive tracking of all arbitrage transactions with analytics
"""

import json
import sqlite3
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, asdict
import pandas as pd
import numpy as np
from enum import Enum

class TransactionStatus(Enum):
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"
    REVERTED = "reverted"

class TransactionType(Enum):
    ARBITRAGE = "arbitrage"
    FLASH_LOAN = "flash_loan"
    LIQUIDATION = "liquidation"
    MEV = "mev"

@dataclass
class Transaction:
    """Transaction data model"""
    id: str
    timestamp: datetime
    type: TransactionType
    status: TransactionStatus
    pair: str
    dex_from: str
    dex_to: str
    amount_in: float
    amount_out: float
    profit: float
    gas_used: int
    gas_price: float
    gas_cost: float
    slippage: float
    mev_protected: bool
    block_number: int
    tx_hash: str
    wallet_address: str
    strategy: str
    execution_time_ms: int
    metadata: Dict[str, Any]

class TransactionHistoryTracker:
    """Advanced transaction history tracking with analytics"""
    
    def __init__(self, db_path: str = "transactions.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._initialize_database()
        
    def _initialize_database(self):
        """Create database tables if they don't exist"""
        cursor = self.conn.cursor()
        
        # Main transactions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id TEXT PRIMARY KEY,
                timestamp DATETIME,
                type TEXT,
                status TEXT,
                pair TEXT,
                dex_from TEXT,
                dex_to TEXT,
                amount_in REAL,
                amount_out REAL,
                profit REAL,
                gas_used INTEGER,
                gas_price REAL,
                gas_cost REAL,
                slippage REAL,
                mev_protected BOOLEAN,
                block_number INTEGER,
                tx_hash TEXT UNIQUE,
                wallet_address TEXT,
                strategy TEXT,
                execution_time_ms INTEGER,
                metadata TEXT
            )
        """)
        
        # Performance metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS performance_metrics (
                date DATE PRIMARY KEY,
                total_transactions INTEGER,
                successful_transactions INTEGER,
                failed_transactions INTEGER,
                total_volume REAL,
                total_profit REAL,
                total_gas_cost REAL,
                average_profit REAL,
                average_slippage REAL,
                success_rate REAL,
                best_pair TEXT,
                best_strategy TEXT,
                mev_protection_rate REAL
            )
        """)
        
        # Hourly statistics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS hourly_stats (
                hour DATETIME PRIMARY KEY,
                transaction_count INTEGER,
                volume REAL,
                profit REAL,
                gas_cost REAL,
                success_rate REAL,
                average_execution_time_ms INTEGER
            )
        """)
        
        # Create indexes for faster queries
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON transactions(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_status ON transactions(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_pair ON transactions(pair)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_profit ON transactions(profit)")
        
        self.conn.commit()
    
    def record_transaction(self, transaction: Transaction) -> bool:
        """Record a new transaction"""
        try:
            cursor = self.conn.cursor()
            
            # Convert transaction to dict
            tx_dict = asdict(transaction)
            tx_dict['timestamp'] = transaction.timestamp.isoformat()
            tx_dict['type'] = transaction.type.value
            tx_dict['status'] = transaction.status.value
            tx_dict['metadata'] = json.dumps(transaction.metadata)
            
            # Insert transaction
            columns = ', '.join(tx_dict.keys())
            placeholders = ', '.join(['?' for _ in tx_dict])
            query = f"INSERT OR REPLACE INTO transactions ({columns}) VALUES ({placeholders})"
            
            cursor.execute(query, list(tx_dict.values()))
            self.conn.commit()
            
            # Update hourly stats
            self._update_hourly_stats(transaction)
            
            return True
            
        except Exception as e:
            print(f"Error recording transaction: {e}")
            return False
    
    def _update_hourly_stats(self, transaction: Transaction):
        """Update hourly statistics"""
        try:
            cursor = self.conn.cursor()
            
            # Round timestamp to hour
            hour = transaction.timestamp.replace(minute=0, second=0, microsecond=0)
            
            # Get existing stats or create new
            cursor.execute("""
                SELECT * FROM hourly_stats WHERE hour = ?
            """, (hour.isoformat(),))
            
            existing = cursor.fetchone()
            
            if existing:
                # Update existing stats
                cursor.execute("""
                    UPDATE hourly_stats SET
                        transaction_count = transaction_count + 1,
                        volume = volume + ?,
                        profit = profit + ?,
                        gas_cost = gas_cost + ?,
                        average_execution_time_ms = 
                            (average_execution_time_ms * transaction_count + ?) / (transaction_count + 1)
                    WHERE hour = ?
                """, (
                    transaction.amount_in,
                    transaction.profit if transaction.status == TransactionStatus.SUCCESS else 0,
                    transaction.gas_cost,
                    transaction.execution_time_ms,
                    hour.isoformat()
                ))
            else:
                # Insert new stats
                cursor.execute("""
                    INSERT INTO hourly_stats 
                    (hour, transaction_count, volume, profit, gas_cost, success_rate, average_execution_time_ms)
                    VALUES (?, 1, ?, ?, ?, ?, ?)
                """, (
                    hour.isoformat(),
                    transaction.amount_in,
                    transaction.profit if transaction.status == TransactionStatus.SUCCESS else 0,
                    transaction.gas_cost,
                    100.0 if transaction.status == TransactionStatus.SUCCESS else 0.0,
                    transaction.execution_time_ms
                ))
            
            self.conn.commit()
            
        except Exception as e:
            print(f"Error updating hourly stats: {e}")
    
    def get_transaction_history(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        status: Optional[TransactionStatus] = None,
        pair: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """Get filtered transaction history"""
        
        query = "SELECT * FROM transactions WHERE 1=1"
        params = []
        
        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date.isoformat())
        
        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date.isoformat())
        
        if status:
            query += " AND status = ?"
            params.append(status.value)
        
        if pair:
            query += " AND pair = ?"
            params.append(pair)
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        
        columns = [description[0] for description in cursor.description]
        transactions = []
        
        for row in cursor.fetchall():
            tx = dict(zip(columns, row))
            tx['metadata'] = json.loads(tx['metadata']) if tx['metadata'] else {}
            transactions.append(tx)
        
        return transactions
    
    def get_performance_metrics(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Calculate comprehensive performance metrics"""
        
        # Build query
        query = "SELECT * FROM transactions WHERE 1=1"
        params = []
        
        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date.isoformat())
        
        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date.isoformat())
        
        # Load transactions into DataFrame
        df = pd.read_sql_query(query, self.conn, params=params)
        
        if df.empty:
            return {}
        
        # Calculate metrics
        metrics = {
            'total_transactions': len(df),
            'successful_transactions': len(df[df['status'] == 'success']),
            'failed_transactions': len(df[df['status'] == 'failed']),
            'success_rate': len(df[df['status'] == 'success']) / len(df) * 100,
            'total_volume': df['amount_in'].sum(),
            'total_profit': df[df['status'] == 'success']['profit'].sum(),
            'total_gas_cost': df['gas_cost'].sum(),
            'average_profit': df[df['status'] == 'success']['profit'].mean(),
            'max_profit': df['profit'].max(),
            'min_profit': df['profit'].min(),
            'average_slippage': df['slippage'].mean(),
            'average_gas_cost': df['gas_cost'].mean(),
            'average_execution_time_ms': df['execution_time_ms'].mean(),
            'mev_protection_rate': len(df[df['mev_protected'] == True]) / len(df) * 100,
            
            # Best performing metrics
            'best_pair': df.groupby('pair')['profit'].sum().idxmax() if not df.empty else None,
            'best_dex': df.groupby('dex_to')['profit'].sum().idxmax() if not df.empty else None,
            'best_strategy': df.groupby('strategy')['profit'].sum().idxmax() if not df.empty else None,
            
            # Time-based metrics
            'most_active_hour': pd.to_datetime(df['timestamp']).dt.hour.mode()[0] if not df.empty else None,
            'transactions_per_hour': len(df) / ((df['timestamp'].max() - df['timestamp'].min()).total_seconds() / 3600) if len(df) > 1 else 0,
            
            # Risk metrics
            'max_drawdown': self._calculate_max_drawdown(df),
            'sharpe_ratio': self._calculate_sharpe_ratio(df),
            'profit_factor': self._calculate_profit_factor(df),
            'win_rate': len(df[(df['status'] == 'success') & (df['profit'] > 0)]) / len(df[df['status'] == 'success']) * 100 if len(df[df['status'] == 'success']) > 0 else 0
        }
        
        return metrics
    
    def _calculate_max_drawdown(self, df: pd.DataFrame) -> float:
        """Calculate maximum drawdown"""
        if df.empty or 'profit' not in df.columns:
            return 0.0
        
        cumulative_profit = df['profit'].cumsum()
        running_max = cumulative_profit.expanding().max()
        drawdown = (cumulative_profit - running_max) / running_max.abs()
        
        return drawdown.min() * 100 if not drawdown.empty else 0.0
    
    def _calculate_sharpe_ratio(self, df: pd.DataFrame, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio"""
        if df.empty or 'profit' not in df.columns:
            return 0.0
        
        returns = df['profit'] / df['amount_in']
        excess_returns = returns - (risk_free_rate / 365)  # Daily risk-free rate
        
        if excess_returns.std() == 0:
            return 0.0
        
        return (excess_returns.mean() / excess_returns.std()) * np.sqrt(365)
    
    def _calculate_profit_factor(self, df: pd.DataFrame) -> float:
        """Calculate profit factor (gross profit / gross loss)"""
        if df.empty:
            return 0.0
        
        gross_profit = df[df['profit'] > 0]['profit'].sum()
        gross_loss = abs(df[df['profit'] < 0]['profit'].sum())
        
        if gross_loss == 0:
            return float('inf') if gross_profit > 0 else 0.0
        
        return gross_profit / gross_loss
    
    def get_hourly_statistics(
        self,
        hours: int = 24
    ) -> List[Dict]:
        """Get hourly statistics for the last N hours"""
        
        start_time = datetime.now() - timedelta(hours=hours)
        
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM hourly_stats 
            WHERE hour >= ? 
            ORDER BY hour DESC
        """, (start_time.isoformat(),))
        
        columns = [description[0] for description in cursor.description]
        stats = []
        
        for row in cursor.fetchall():
            stat = dict(zip(columns, row))
            stats.append(stat)
        
        return stats
    
    def get_top_opportunities(self, limit: int = 10) -> List[Dict]:
        """Get top profitable opportunities"""
        
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT pair, dex_from, dex_to, strategy,
                   COUNT(*) as count,
                   SUM(profit) as total_profit,
                   AVG(profit) as avg_profit,
                   AVG(slippage) as avg_slippage,
                   AVG(execution_time_ms) as avg_execution_time
            FROM transactions
            WHERE status = 'success' AND profit > 0
            GROUP BY pair, dex_from, dex_to, strategy
            ORDER BY total_profit DESC
            LIMIT ?
        """, (limit,))
        
        columns = [description[0] for description in cursor.description]
        opportunities = []
        
        for row in cursor.fetchall():
            opp = dict(zip(columns, row))
            opportunities.append(opp)
        
        return opportunities
    
    def export_to_csv(self, filepath: str, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None):
        """Export transaction history to CSV"""
        
        transactions = self.get_transaction_history(start_date, end_date, limit=1000000)
        df = pd.DataFrame(transactions)
        df.to_csv(filepath, index=False)
        
        return filepath
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        
        # Get metrics for different time periods
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'daily_metrics': self.get_performance_metrics(today),
            'weekly_metrics': self.get_performance_metrics(week_ago),
            'monthly_metrics': self.get_performance_metrics(month_ago),
            'all_time_metrics': self.get_performance_metrics(),
            'top_opportunities': self.get_top_opportunities(),
            'hourly_stats': self.get_hourly_statistics(24),
            'recent_transactions': self.get_transaction_history(limit=20)
        }
        
        return report
    
    def close(self):
        """Close database connection"""
        self.conn.close()
