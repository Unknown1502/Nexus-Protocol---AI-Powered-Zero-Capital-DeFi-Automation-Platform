"""
Database Manager for Persistent Storage
"""

import sqlite3
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import asyncio
from contextlib import asynccontextmanager
import aiosqlite
import pandas as pd

logger = logging.getLogger(__name__)

class DatabaseManager:
    """
    Manages all database operations for the Nexus Protocol
    """
    
    def __init__(self, db_path: str = "backend/data/nexus_protocol.db"):
        self.db_path = db_path
        self.connection = None
        
    async def initialize(self):
        """Initialize database and create tables"""
        logger.info("🗄️ Initializing Database Manager...")
        
        try:
            async with aiosqlite.connect(self.db_path) as db:
                # Enable foreign keys
                await db.execute("PRAGMA foreign_keys = ON")
                
                # Create tables
                await self._create_tables(db)
                await db.commit()
                
            logger.info("✅ Database initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize database: {e}")
            raise
    
    async def _create_tables(self, db):
        """Create all necessary tables"""
        
        # Consciousness states table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS consciousness_states (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_id TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                awareness_level REAL,
                confidence REAL,
                emotional_state TEXT,
                intuition_strength REAL,
                focus TEXT,
                personality_traits TEXT,
                metadata TEXT
            )
        """)
        
        # Trading history table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trade_id TEXT UNIQUE NOT NULL,
                entity_id TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                symbol TEXT NOT NULL,
                side TEXT NOT NULL,
                quantity REAL NOT NULL,
                price REAL NOT NULL,
                commission REAL,
                pnl REAL,
                order_type TEXT,
                metadata TEXT
            )
        """)
        
        # Positions table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS positions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                position_id TEXT UNIQUE NOT NULL,
                entity_id TEXT NOT NULL,
                symbol TEXT NOT NULL,
                side TEXT NOT NULL,
                quantity REAL NOT NULL,
                entry_price REAL NOT NULL,
                current_price REAL,
                opened_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                closed_at DATETIME,
                status TEXT,
                realized_pnl REAL,
                unrealized_pnl REAL,
                metadata TEXT
            )
        """)
        
        # Market data table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS market_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                symbol TEXT NOT NULL,
                price REAL NOT NULL,
                volume REAL,
                high_24h REAL,
                low_24h REAL,
                price_change_24h REAL,
                volatility REAL,
                rsi REAL,
                metadata TEXT,
                UNIQUE(timestamp, symbol)
            )
        """)
        
        # Sentiment data table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS sentiment_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                symbol TEXT NOT NULL,
                overall_sentiment REAL,
                sentiment_label TEXT,
                fear_greed_index REAL,
                social_volume INTEGER,
                news_volume INTEGER,
                confidence REAL,
                metadata TEXT
            )
        """)
        
        # Pattern detections table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS pattern_detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                symbol TEXT NOT NULL,
                pattern_type TEXT NOT NULL,
                confidence REAL,
                timeframe TEXT,
                price_target REAL,
                stop_loss REAL,
                description TEXT,
                metadata TEXT
            )
        """)
        
        # Collective decisions table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS collective_decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                decision_id TEXT UNIQUE NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                decision_type TEXT NOT NULL,
                proposal TEXT,
                votes_for INTEGER,
                votes_against INTEGER,
                consensus_reached BOOLEAN,
                executed BOOLEAN,
                result TEXT,
                metadata TEXT
            )
        """)
        
        # Memory palace entries
        await db.execute("""
            CREATE TABLE IF NOT EXISTS memory_palace (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_id TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                memory_type TEXT NOT NULL,
                content TEXT NOT NULL,
                emotional_weight REAL,
                importance REAL,
                associations TEXT,
                metadata TEXT
            )
        """)
        
        # Performance metrics table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS performance_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_id TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                metric_type TEXT NOT NULL,
                value REAL NOT NULL,
                metadata TEXT
            )
        """)
        
        # Create indexes for better query performance
        await db.execute("CREATE INDEX IF NOT EXISTS idx_trades_entity ON trades(entity_id)")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_trades_timestamp ON trades(timestamp)")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_market_data_symbol ON market_data(symbol)")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_consciousness_entity ON consciousness_states(entity_id)")
    
    @asynccontextmanager
    async def get_connection(self):
        """Get database connection context manager"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            yield db
    
    # Consciousness State Operations
    
    async def save_consciousness_state(self, entity_id: str, state: Dict[str, Any]):
        """Save consciousness state to database"""
        try:
            async with self.get_connection() as db:
                await db.execute("""
                    INSERT INTO consciousness_states 
                    (entity_id, awareness_level, confidence, emotional_state, 
                     intuition_strength, focus, personality_traits, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    entity_id,
                    state.get('awareness_level', 0.5),
                    state.get('confidence', 0.5),
                    json.dumps(state.get('emotional_state', {})),
                    state.get('intuition_strength', 0.5),
                    state.get('focus', 'neutral'),
                    json.dumps(state.get('personality_traits', {})),
                    json.dumps(state.get('metadata', {}))
                ))
                await db.commit()
                
        except Exception as e:
            logger.error(f"Error saving consciousness state: {e}")
    
    async def get_consciousness_history(self, entity_id: str, limit: int = 100) -> List[Dict]:
        """Get consciousness state history for an entity"""
        try:
            async with self.get_connection() as db:
                cursor = await db.execute("""
                    SELECT * FROM consciousness_states 
                    WHERE entity_id = ? 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (entity_id, limit))
                
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Error getting consciousness history: {e}")
            return []
    
    # Trading Operations
    
    async def save_trade(self, trade: Dict[str, Any]):
        """Save trade to database"""
        try:
            async with self.get_connection() as db:
                await db.execute("""
                    INSERT INTO trades 
                    (trade_id, entity_id, symbol, side, quantity, price, 
                     commission, pnl, order_type, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    trade['trade_id'],
                    trade['entity_id'],
                    trade['symbol'],
                    trade['side'],
                    trade['quantity'],
                    trade['price'],
                    trade.get('commission', 0),
                    trade.get('pnl', 0),
                    trade.get('order_type', 'market'),
                    json.dumps(trade.get('metadata', {}))
                ))
                await db.commit()
                
        except Exception as e:
            logger.error(f"Error saving trade: {e}")
    
    async def get_trade_history(self, entity_id: Optional[str] = None, 
                               symbol: Optional[str] = None,
                               limit: int = 100) -> List[Dict]:
        """Get trade history with optional filters"""
        try:
            async with self.get_connection() as db:
                query = "SELECT * FROM trades WHERE 1=1"
                params = []
                
                if entity_id:
                    query += " AND entity_id = ?"
                    params.append(entity_id)
                
                if symbol:
                    query += " AND symbol = ?"
                    params.append(symbol)
                
                query += " ORDER BY timestamp DESC LIMIT ?"
                params.append(limit)
                
                cursor = await db.execute(query, params)
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Error getting trade history: {e}")
            return []
    
    # Market Data Operations
    
    async def save_market_data(self, data: Dict[str, Any]):
        """Save market data snapshot"""
        try:
            async with self.get_connection() as db:
                await db.execute("""
                    INSERT OR REPLACE INTO market_data 
                    (timestamp, symbol, price, volume, high_24h, low_24h, 
                     price_change_24h, volatility, rsi, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    data.get('timestamp', datetime.now()),
                    data['symbol'],
                    data['price'],
                    data.get('volume', 0),
                    data.get('high_24h', 0),
                    data.get('low_24h', 0),
                    data.get('price_change_24h', 0),
                    data.get('volatility', 0),
                    data.get('rsi', 50),
                    json.dumps(data.get('metadata', {}))
                ))
                await db.commit()
                
        except Exception as e:
            logger.error(f"Error saving market data: {e}")
    
    async def get_market_data_history(self, symbol: str, 
                                     start_time: Optional[datetime] = None,
                                     end_time: Optional[datetime] = None) -> pd.DataFrame:
        """Get market data history as DataFrame"""
        try:
            async with self.get_connection() as db:
                query = "SELECT * FROM market_data WHERE symbol = ?"
                params = [symbol]
                
                if start_time:
                    query += " AND timestamp >= ?"
                    params.append(start_time)
                
                if end_time:
                    query += " AND timestamp <= ?"
                    params.append(end_time)
                
                query += " ORDER BY timestamp"
                
                cursor = await db.execute(query, params)
                rows = await cursor.fetchall()
                
                if rows:
                    df = pd.DataFrame([dict(row) for row in rows])
                    df['timestamp'] = pd.to_datetime(df['timestamp'])
                    df.set_index('timestamp', inplace=True)
                    return df
                
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error getting market data history: {e}")
            return pd.DataFrame()
    
    # Sentiment Data Operations
    
    async def save_sentiment_data(self, data: Dict[str, Any]):
        """Save sentiment analysis data"""
        try:
            async with self.get_connection() as db:
                await db.execute("""
                    INSERT INTO sentiment_data 
                    (symbol, overall_sentiment, sentiment_label, fear_greed_index,
                     social_volume, news_volume, confidence, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    data['symbol'],
                    data.get('overall_sentiment', 0),
                    data.get('sentiment_label', 'neutral'),
                    data.get('fear_greed_index', 50),
                    data.get('social_volume', 0),
                    data.get('news_volume', 0),
                    data.get('confidence', 0.5),
                    json.dumps(data.get('metadata', {}))
                ))
                await db.commit()
                
        except Exception as e:
            logger.error(f"Error saving sentiment data: {e}")
    
    # Pattern Detection Operations
    
    async def save_pattern_detection(self, pattern: Dict[str, Any]):
        """Save detected pattern"""
        try:
            async with self.get_connection() as db:
                await db.execute("""
                    INSERT INTO pattern_detections 
                    (symbol, pattern_type, confidence, timeframe, 
                     price_target, stop_loss, description, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    pattern['symbol'],
                    pattern['pattern_type'],
                    pattern.get('confidence', 0.5),
                    pattern.get('timeframe', '1h'),
                    pattern.get('price_target'),
                    pattern.get('stop_loss'),
                    pattern.get('description', ''),
                    json.dumps(pattern.get('metadata', {}))
                ))
                await db.commit()
                
        except Exception as e:
            logger.error(f"Error saving pattern detection: {e}")
    
    async def get_recent_patterns(self, symbol: Optional[str] = None, 
                                 limit: int = 50) -> List[Dict]:
        """Get recent pattern detections"""
        try:
            async with self.get_connection() as db:
                query = "SELECT * FROM pattern_detections"
                params = []
                
                if symbol:
                    query += " WHERE symbol = ?"
                    params.append(symbol)
                
                query += " ORDER BY timestamp DESC LIMIT ?"
                params.append(limit)
                
                cursor = await db.execute(query, params)
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Error getting recent patterns: {e}")
            return []
    
    # Memory Palace Operations
    
    async def save_memory(self, entity_id: str, memory: Dict[str, Any]):
        """Save memory to the palace"""
        try:
            async with self.get_connection() as db:
                await db.execute("""
                    INSERT INTO memory_palace 
                    (entity_id, memory_type, content, emotional_weight, 
                     importance, associations, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    entity_id,
                    memory['memory_type'],
                    memory['content'],
                    memory.get('emotional_weight', 0.5),
                    memory.get('importance', 0.5),
                    json.dumps(memory.get('associations', [])),
                    json.dumps(memory.get('metadata', {}))
                ))
                await db.commit()
                
        except Exception as e:
            logger.error(f"Error saving memory: {e}")
    
    async def retrieve_memories(self, entity_id: str, 
                              memory_type: Optional[str] = None,
                              min_importance: float = 0.0) -> List[Dict]:
        """Retrieve memories from the palace"""
        try:
            async with self.get_connection() as db:
                query = "SELECT * FROM memory_palace WHERE entity_id = ?"
                params = [entity_id]
                
                if memory_type:
                    query += " AND memory_type = ?"
                    params.append(memory_type)
                
                query += " AND importance >= ?"
                params.append(min_importance)
                
                query += " ORDER BY importance DESC, timestamp DESC"
                
                cursor = await db.execute(query, params)
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Error retrieving memories: {e}")
            return []
    
    # Performance Metrics Operations
    
    async def save_performance_metric(self, entity_id: str, 
                                     metric_type: str, value: float):
        """Save performance metric"""
        try:
            async with self.get_connection() as db:
                await db.execute("""
                    INSERT INTO performance_metrics 
                    (entity_id, metric_type, value, metadata)
                    VALUES (?, ?, ?, ?)
                """, (
                    entity_id,
                    metric_type,
                    value,
                    json.dumps({'timestamp': datetime.now().isoformat()})
                ))
                await db.commit()
                
        except Exception as e:
            logger.error(f"Error saving performance metric: {e}")
    
    async def get_performance_metrics(self, entity_id: str, 
                                     metric_type: Optional[str] = None) -> pd.DataFrame:
        """Get performance metrics as DataFrame"""
        try:
            async with self.get_connection() as db:
                query = "SELECT * FROM performance_metrics WHERE entity_id = ?"
                params = [entity_id]
                
                if metric_type:
                    query += " AND metric_type = ?"
                    params.append(metric_type)
                
                query += " ORDER BY timestamp"
                
                cursor = await db.execute(query, params)
                rows = await cursor.fetchall()
                
                if rows:
                    df = pd.DataFrame([dict(row) for row in rows])
                    df['timestamp'] = pd.to_datetime(df['timestamp'])
                    return df
                
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error getting performance metrics: {e}")
            return pd.DataFrame()
    
    # Collective Decision Operations
    
    async def save_collective_decision(self, decision: Dict[str, Any]):
        """Save collective decision"""
        try:
            async with self.get_connection() as db:
                await db.execute("""
                    INSERT INTO collective_decisions 
                    (decision_id, decision_type, proposal, votes_for, 
                     votes_against, consensus_reached, executed, result, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    decision['decision_id'],
                    decision['decision_type'],
                    json.dumps(decision['proposal']),
                    decision.get('votes_for', 0),
                    decision.get('votes_against', 0),
                    decision.get('consensus_reached', False),
                    decision.get('executed', False),
                    decision.get('result', ''),
                    json.dumps(decision.get('metadata', {}))
                ))
                await db.commit()
                
        except Exception as e:
            logger.error(f"Error saving collective decision: {e}")
    
    # Analytics and Reporting
    
    async def get_entity_statistics(self, entity_id: str) -> Dict[str, Any]:
        """Get comprehensive statistics for an entity"""
        try:
            async with self.get_connection() as db:
                stats = {}
                
                # Trading statistics
                cursor = await db.execute("""
                    SELECT 
                        COUNT(*) as total_trades,
                        SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) as winning_trades,
                        SUM(pnl) as total_pnl,
                        AVG(pnl) as avg_pnl,
                        MAX(pnl) as best_trade,
                        MIN(pnl) as worst_trade
                    FROM trades 
                    WHERE entity_id = ?
                """, (entity_id,))
                
                trade_stats = await cursor.fetchone()
                stats['trading'] = dict(trade_stats) if trade_stats else {}
                
                # Consciousness statistics
                cursor = await db.execute("""
                    SELECT 
                        AVG(awareness_level) as avg_awareness,
                        AVG(confidence) as avg_confidence,
                        AVG(intuition_strength) as avg_intuition
                    FROM consciousness_states 
                    WHERE entity_id = ?
                    AND timestamp > datetime('now', '-7 days')
                """, (entity_id,))
                
                consciousness_stats = await cursor.fetchone()
                stats['consciousness'] = dict(consciousness_stats) if consciousness_stats else {}
                
                # Memory statistics
                cursor = await db.execute("""
                    SELECT 
                        COUNT(*) as total_memories,
                        AVG(importance) as avg_importance,
                        AVG(emotional_weight) as avg_emotional_weight
                    FROM memory_palace 
                    WHERE entity_id = ?
                """, (entity_id,))
                
                memory_stats = await cursor.fetchone()
                stats['memory'] = dict(memory_stats) if memory_stats else {}
                
                return stats
                
        except Exception as e:
            logger.error(f"Error getting entity statistics: {e}")
            return {}
    
    async def cleanup_old_data(self, days_to_keep: int = 30):
        """Clean up old data to manage database size"""
        try:
            async with self.get_connection() as db:
                cutoff_date = datetime.now() - timedelta(days=days_to_keep)
                
                # Clean up old market data (keep only daily summaries)
                await db.execute("""
                    DELETE FROM market_data 
                    WHERE timestamp < ? 
                    AND id NOT IN (
                        SELECT MIN(id) 
                        FROM market_data 
                        WHERE timestamp < ?
                        GROUP BY DATE(timestamp), symbol
                    )
                """, (cutoff_date, cutoff_date))
                
                # Clean up old consciousness states (keep only important ones)
                await db.execute("""
                    DELETE FROM consciousness_states 
                    WHERE timestamp < ? 
                    AND awareness_level < 0.7
                    AND confidence < 0.7
                """, (cutoff_date,))
                
                await db.commit()
                logger.info(f"Cleaned up data older than {days_to_keep} days")
                
        except Exception as e:
            logger.error(f"Error cleaning up old data: {e}")
