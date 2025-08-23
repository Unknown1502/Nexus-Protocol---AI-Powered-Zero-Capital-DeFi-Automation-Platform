"""
Real FastAPI Backend with All Working Components
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import asyncio
import logging
import json
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Import all real components
from src.core.nexus_integration import NexusProtocolIntegration
from src.data.collectors.real_market_data import RealMarketDataCollector
from src.data.collectors.sentiment_analyzer import RealSentimentAnalyzer
from src.consciousness.neural_networks.trained_emotion_classifier import TrainedEmotionClassifier
from src.consciousness.neural_networks.real_pattern_recognition import RealPatternRecognition
from src.defi.trading.real_trading_engine import RealTradingEngine, OrderType
from src.database.database_manager import DatabaseManager
from src.api.websocket_server import NexusWebSocketServer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Nexus Consciousness Protocol API",
    description="Real implementation with live data and working AI models",
    version="2.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
nexus_integration: Optional[NexusProtocolIntegration] = None
ws_server: Optional[NexusWebSocketServer] = None
background_tasks = set()

# Pydantic models
class MarketDataResponse(BaseModel):
    symbol: str
    price: float
    volume_24h: float
    price_change_24h: float
    high_24h: float
    low_24h: float
    volatility: float
    rsi: float
    timestamp: str

class SentimentResponse(BaseModel):
    symbol: str
    overall_sentiment: float
    sentiment_label: str
    fear_greed_index: int
    confidence: float
    emotions: Dict[str, float]

class PatternResponse(BaseModel):
    pattern_type: str
    confidence: float
    timeframe: str
    price_target: Optional[float]
    stop_loss: Optional[float]
    description: str

class ConsciousnessStateResponse(BaseModel):
    entity_id: str
    awareness_level: float
    confidence: float
    emotional_state: Dict[str, float]
    focus: str
    intuition_strength: float
    personality_traits: Dict[str, float]

class TradingDecisionResponse(BaseModel):
    entity_id: str
    action: str
    symbol: str
    confidence: float
    quantity: float
    reasoning: List[str]

class PerformanceMetricsResponse(BaseModel):
    total_balance: float
    total_pnl: float
    win_rate: float
    sharpe_ratio: float
    max_drawdown: float
    total_trades: int
    open_positions: int
    successful_trades: int

class TradeRequest(BaseModel):
    symbol: str
    action: str  # buy/sell
    quantity: float
    order_type: str = "market"
    price: Optional[float] = None

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize all components on startup"""
    global nexus_integration, ws_server
    
    try:
        logger.info("🚀 Starting Nexus Protocol API...")
        
        # Initialize integration
        nexus_integration = NexusProtocolIntegration()
        await nexus_integration.initialize()
        
        # Initialize WebSocket server
        ws_server = NexusWebSocketServer()
        
        # Start background trading loop
        task = asyncio.create_task(run_background_trading())
        background_tasks.add(task)
        task.add_done_callback(background_tasks.discard)
        
        logger.info("✅ Nexus Protocol API started successfully!")
        
    except Exception as e:
        logger.error(f"❌ Failed to start API: {e}")
        raise

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    global nexus_integration
    
    if nexus_integration:
        await nexus_integration.shutdown()
    
    # Cancel background tasks
    for task in background_tasks:
        task.cancel()

# Background trading loop
async def run_background_trading():
    """Run continuous trading in background"""
    while True:
        try:
            if nexus_integration:
                await nexus_integration.run_trading_cycle()
                
                # Broadcast updates via WebSocket
                if ws_server:
                    # Send performance update
                    status = nexus_integration.trading_engine.get_account_status()
                    await ws_server.broadcast_performance_update(status)
                    
            await asyncio.sleep(300)  # 5 minutes
            
        except Exception as e:
            logger.error(f"Error in background trading: {e}")
            await asyncio.sleep(60)

# API Endpoints

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Nexus Consciousness Protocol",
        "status": "operational",
        "version": "2.0.0",
        "features": [
            "Real market data",
            "Sentiment analysis",
            "Pattern recognition",
            "Paper trading",
            "AI consciousness",
            "Database persistence"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "integration": nexus_integration is not None,
            "database": True,
            "websocket": ws_server is not None
        }
    }

@app.get("/market/{symbol}", response_model=MarketDataResponse)
async def get_market_data(symbol: str):
    """Get real market data for a symbol"""
    try:
        if not nexus_integration:
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        data = await nexus_integration.market_data_collector.fetch_market_data(symbol)
        
        return MarketDataResponse(
            symbol=symbol,
            price=data.price,
            volume_24h=data.volume_24h,
            price_change_24h=data.price_change_24h,
            high_24h=data.high_24h,
            low_24h=data.low_24h,
            volatility=data.volatility,
            rsi=data.rsi,
            timestamp=data.timestamp
        )
        
    except Exception as e:
        logger.error(f"Error fetching market data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sentiment/{symbol}", response_model=SentimentResponse)
async def get_sentiment(symbol: str):
    """Get sentiment analysis for a symbol"""
    try:
        if not nexus_integration:
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        sentiment = await nexus_integration.sentiment_analyzer.analyze_market_sentiment(symbol)
        
        # Get emotions from classifier
        market_data = await nexus_integration.market_data_collector.fetch_market_data(symbol)
        emotions = await nexus_integration.emotion_classifier.classify_market_emotions(
            {
                'price': market_data.price,
                'volume_24h': market_data.volume_24h,
                'price_change_24h': market_data.price_change_24h
            },
            {
                'overall_sentiment': sentiment.overall_sentiment,
                'fear_greed_index': sentiment.fear_greed_index
            }
        )
        
        return SentimentResponse(
            symbol=symbol,
            overall_sentiment=sentiment.overall_sentiment,
            sentiment_label=sentiment.sentiment_label,
            fear_greed_index=sentiment.fear_greed_index,
            confidence=sentiment.confidence,
            emotions=emotions
        )
        
    except Exception as e:
        logger.error(f"Error analyzing sentiment: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/patterns/{symbol}", response_model=List[PatternResponse])
async def get_patterns(symbol: str):
    """Get detected patterns for a symbol"""
    try:
        if not nexus_integration:
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        # Get price history
        price_history = await nexus_integration._get_price_history(symbol)
        
        if len(price_history) < 20:
            return []
        
        patterns = await nexus_integration.pattern_recognition.detect_patterns(
            price_history,
            timeframe='1h'
        )
        
        return [
            PatternResponse(
                pattern_type=p.pattern_type,
                confidence=p.confidence,
                timeframe=p.timeframe,
                price_target=p.price_target,
                stop_loss=p.stop_loss,
                description=p.description
            )
            for p in patterns[:10]  # Limit to top 10
        ]
        
    except Exception as e:
        logger.error(f"Error detecting patterns: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/consciousness", response_model=List[ConsciousnessStateResponse])
async def get_consciousness_states():
    """Get consciousness states for all entities"""
    try:
        if not nexus_integration:
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        states = []
        for entity_id, engine in nexus_integration.consciousness_engines.items():
            state = engine.get_current_state()
            matrix = nexus_integration.personality_matrices[entity_id]
            
            states.append(ConsciousnessStateResponse(
                entity_id=entity_id,
                awareness_level=state.awareness_level,
                confidence=state.confidence,
                emotional_state=state.emotional_state,
                focus=state.focus,
                intuition_strength=state.intuition_strength,
                personality_traits=matrix.get_personality_traits()
            ))
        
        return states
        
    except Exception as e:
        logger.error(f"Error getting consciousness states: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/consciousness/{entity_id}", response_model=ConsciousnessStateResponse)
async def get_entity_consciousness(entity_id: str):
    """Get consciousness state for specific entity"""
    try:
        if not nexus_integration:
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        if entity_id not in nexus_integration.consciousness_engines:
            raise HTTPException(status_code=404, detail="Entity not found")
        
        engine = nexus_integration.consciousness_engines[entity_id]
        state = engine.get_current_state()
        matrix = nexus_integration.personality_matrices[entity_id]
        
        return ConsciousnessStateResponse(
            entity_id=entity_id,
            awareness_level=state.awareness_level,
            confidence=state.confidence,
            emotional_state=state.emotional_state,
            focus=state.focus,
            intuition_strength=state.intuition_strength,
            personality_traits=matrix.get_personality_traits()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting entity consciousness: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/trading/decisions", response_model=List[TradingDecisionResponse])
async def get_trading_decisions():
    """Get recent trading decisions"""
    try:
        if not nexus_integration:
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        # Get decisions from database
        decisions = await nexus_integration.database.get_recent_trades(limit=10)
        
        return [
            TradingDecisionResponse(
                entity_id=d.get('entity_id', 'collective'),
                action=d.get('side', 'hold'),
                symbol=d.get('symbol', ''),
                confidence=d.get('confidence', 0.5),
                quantity=d.get('quantity', 0),
                reasoning=d.get('reasoning', [])
            )
            for d in decisions
        ]
        
    except Exception as e:
        logger.error(f"Error getting trading decisions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/trading/execute")
async def execute_trade(trade: TradeRequest):
    """Execute a manual trade"""
    try:
        if not nexus_integration:
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        # Place order
        order = await nexus_integration.trading_engine.place_order(
            symbol=trade.symbol,
            side=trade.action,
            quantity=trade.quantity,
            order_type=OrderType[trade.order_type.upper()],
            price=trade.price,
            metadata={'source': 'manual', 'timestamp': datetime.now().isoformat()}
        )
        
        if order:
            # Broadcast via WebSocket
            if ws_server:
                await ws_server.broadcast_trade_event({
                    'entity_id': 'manual',
                    'symbol': trade.symbol,
                    'action': trade.action,
                    'quantity': trade.quantity,
                    'price': order.filled_price,
                    'confidence': 1.0,
                    'pnl': 0
                })
            
            return {
                "success": True,
                "order_id": order.order_id,
                "status": order.status.value,
                "filled_price": order.filled_price,
                "commission": order.commission
            }
        else:
            return {"success": False, "error": "Order failed"}
            
    except Exception as e:
        logger.error(f"Error executing trade: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/performance", response_model=PerformanceMetricsResponse)
async def get_performance_metrics():
    """Get overall performance metrics"""
    try:
        if not nexus_integration:
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        status = nexus_integration.trading_engine.get_account_status()
        
        return PerformanceMetricsResponse(
            total_balance=status['balance'],
            total_pnl=status['total_pnl'],
            win_rate=status['win_rate'],
            sharpe_ratio=status['sharpe_ratio'],
            max_drawdown=status['max_drawdown'],
            total_trades=nexus_integration.total_trades,
            open_positions=len(status['positions']),
            successful_trades=nexus_integration.successful_trades
        )
        
    except Exception as e:
        logger.error(f"Error getting performance metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/positions")
async def get_positions():
    """Get current open positions"""
    try:
        if not nexus_integration:
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        positions = nexus_integration.trading_engine.get_positions()
        
        return {
            "positions": positions,
            "total_value": sum(p['current_value'] for p in positions),
            "total_pnl": sum(p['unrealized_pnl'] for p in positions)
        }
        
    except Exception as e:
        logger.error(f"Error getting positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/memory/{entity_id}")
async def get_entity_memories(entity_id: str, limit: int = 10):
    """Get memories from entity's memory palace"""
    try:
        if not nexus_integration:
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        if entity_id not in nexus_integration.memory_palaces:
            raise HTTPException(status_code=404, detail="Entity not found")
        
        palace = nexus_integration.memory_palaces[entity_id]
        memories = await palace.recall_memories(count=limit)
        
        return {
            "entity_id": entity_id,
            "memories": [
                {
                    "content": m.content,
                    "importance": m.importance,
                    "emotional_weight": m.emotional_weight,
                    "timestamp": m.timestamp.isoformat() if hasattr(m.timestamp, 'isoformat') else str(m.timestamp)
                }
                for m in memories
            ]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting memories: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/collective/decision")
async def get_collective_decision():
    """Get latest collective decision from hive mind"""
    try:
        if not nexus_integration:
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        # Get from database
        decisions = await nexus_integration.database.get_collective_decisions(limit=1)
        
        if decisions:
            return decisions[0]
        else:
            return {"message": "No collective decisions yet"}
            
    except Exception as e:
        logger.error(f"Error getting collective decision: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await websocket.accept()
    
    if ws_server:
        await ws_server.register_client(websocket)
        
        try:
            while True:
                data = await websocket.receive_text()
                await ws_server.handle_client_message(websocket, data)
        except WebSocketDisconnect:
            await ws_server.unregister_client(websocket)

@app.get("/config")
async def get_configuration():
    """Get current system configuration"""
    if not nexus_integration:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    return {
        "entities": list(nexus_integration.entities.keys()),
        "trading_symbols": nexus_integration.trading_symbols,
        "update_intervals": {
            "market": nexus_integration.market_update_interval,
            "trading": nexus_integration.trading_interval,
            "consciousness": nexus_integration.consciousness_update_interval
        },
        "risk_parameters": {
            "max_position_size": 0.1,
            "risk_per_trade": 0.02,
            "min_confidence": 0.6
        }
    }

@app.post("/config/update")
async def update_configuration(config: Dict[str, Any]):
    """Update system configuration"""
    try:
        if not nexus_integration:
            raise HTTPException(status_code=503, detail="Service not initialized")
        
        # Update intervals if provided
        if "market_update_interval" in config:
            nexus_integration.market_update_interval = config["market_update_interval"]
        
        if "trading_interval" in config:
            nexus_integration.trading_interval = config["trading_interval"]
        
        if "consciousness_update_interval" in config:
            nexus_integration.consciousness_update_interval = config["consciousness_update_interval"]
        
        return {"success": True, "message": "Configuration updated"}
        
    except Exception as e:
        logger.error(f"Error updating configuration: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Run the API
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "real_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
