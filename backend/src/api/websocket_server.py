"""
WebSocket Server for Real-time Updates
"""

import asyncio
import json
import logging
from typing import Dict, Set, Any
from datetime import datetime
import websockets
from websockets.server import WebSocketServerProtocol

logger = logging.getLogger(__name__)

class NexusWebSocketServer:
    """
    WebSocket server for real-time communication with frontend
    """
    
    def __init__(self, host: str = "localhost", port: int = 8765):
        self.host = host
        self.port = port
        self.clients: Set[WebSocketServerProtocol] = set()
        self.market_data_cache: Dict[str, Any] = {}
        self.consciousness_states: Dict[str, Any] = {}
        self.trading_events: list = []
        
    async def register_client(self, websocket: WebSocketServerProtocol):
        """Register a new client connection"""
        self.clients.add(websocket)
        logger.info(f"Client connected. Total clients: {len(self.clients)}")
        
        # Send initial data
        await self.send_initial_data(websocket)
        
    async def unregister_client(self, websocket: WebSocketServerProtocol):
        """Unregister a client connection"""
        self.clients.remove(websocket)
        logger.info(f"Client disconnected. Total clients: {len(self.clients)}")
        
    async def send_initial_data(self, websocket: WebSocketServerProtocol):
        """Send initial data to newly connected client"""
        initial_data = {
            "type": "initial",
            "timestamp": datetime.now().isoformat(),
            "market_data": self.market_data_cache,
            "consciousness_states": self.consciousness_states,
            "recent_trades": self.trading_events[-10:] if self.trading_events else []
        }
        
        await websocket.send(json.dumps(initial_data))
        
    async def broadcast_market_update(self, symbol: str, data: Dict[str, Any]):
        """Broadcast market data update to all clients"""
        self.market_data_cache[symbol] = data
        
        message = {
            "type": "market_update",
            "timestamp": datetime.now().isoformat(),
            "symbol": symbol,
            "data": {
                "price": data.get("price", 0),
                "volume": data.get("volume_24h", 0),
                "change_24h": data.get("price_change_24h", 0),
                "high_24h": data.get("high_24h", 0),
                "low_24h": data.get("low_24h", 0),
                "rsi": data.get("rsi", 50),
                "volatility": data.get("volatility", 0)
            }
        }
        
        await self._broadcast(message)
        
    async def broadcast_consciousness_update(self, entity_id: str, state: Dict[str, Any]):
        """Broadcast consciousness state update"""
        self.consciousness_states[entity_id] = state
        
        message = {
            "type": "consciousness_update",
            "timestamp": datetime.now().isoformat(),
            "entity_id": entity_id,
            "state": {
                "awareness_level": state.get("awareness_level", 0.5),
                "confidence": state.get("confidence", 0.5),
                "emotional_state": state.get("emotional_state", {}),
                "focus": state.get("focus", "neutral"),
                "intuition_strength": state.get("intuition_strength", 0.5)
            }
        }
        
        await self._broadcast(message)
        
    async def broadcast_trade_event(self, trade: Dict[str, Any]):
        """Broadcast trading event"""
        self.trading_events.append(trade)
        if len(self.trading_events) > 100:
            self.trading_events = self.trading_events[-100:]
        
        message = {
            "type": "trade_event",
            "timestamp": datetime.now().isoformat(),
            "trade": {
                "entity_id": trade.get("entity_id", "unknown"),
                "symbol": trade.get("symbol", ""),
                "action": trade.get("action", ""),
                "quantity": trade.get("quantity", 0),
                "price": trade.get("price", 0),
                "confidence": trade.get("confidence", 0),
                "pnl": trade.get("pnl", 0)
            }
        }
        
        await self._broadcast(message)
        
    async def broadcast_pattern_detection(self, symbol: str, patterns: list):
        """Broadcast detected patterns"""
        message = {
            "type": "pattern_detection",
            "timestamp": datetime.now().isoformat(),
            "symbol": symbol,
            "patterns": [
                {
                    "type": p.get("pattern_type", ""),
                    "confidence": p.get("confidence", 0),
                    "price_target": p.get("price_target", 0),
                    "stop_loss": p.get("stop_loss", 0),
                    "description": p.get("description", "")
                }
                for p in patterns[:5]  # Limit to top 5 patterns
            ]
        }
        
        await self._broadcast(message)
        
    async def broadcast_sentiment_update(self, symbol: str, sentiment: Dict[str, Any]):
        """Broadcast sentiment analysis update"""
        message = {
            "type": "sentiment_update",
            "timestamp": datetime.now().isoformat(),
            "symbol": symbol,
            "sentiment": {
                "overall": sentiment.get("overall_sentiment", 0),
                "label": sentiment.get("sentiment_label", "neutral"),
                "fear_greed": sentiment.get("fear_greed_index", 50),
                "confidence": sentiment.get("confidence", 0.5)
            }
        }
        
        await self._broadcast(message)
        
    async def broadcast_collective_decision(self, decision: Dict[str, Any]):
        """Broadcast collective hive mind decision"""
        message = {
            "type": "collective_decision",
            "timestamp": datetime.now().isoformat(),
            "decision": {
                "action": decision.get("action", "hold"),
                "symbol": decision.get("symbol", ""),
                "confidence": decision.get("confidence", 0),
                "votes": decision.get("votes", {}),
                "reasoning": decision.get("reasoning", [])
            }
        }
        
        await self._broadcast(message)
        
    async def broadcast_performance_update(self, metrics: Dict[str, Any]):
        """Broadcast performance metrics update"""
        message = {
            "type": "performance_update",
            "timestamp": datetime.now().isoformat(),
            "metrics": {
                "total_balance": metrics.get("balance", 100000),
                "total_pnl": metrics.get("total_pnl", 0),
                "win_rate": metrics.get("win_rate", 0),
                "sharpe_ratio": metrics.get("sharpe_ratio", 0),
                "max_drawdown": metrics.get("max_drawdown", 0),
                "total_trades": metrics.get("total_trades", 0),
                "open_positions": metrics.get("open_positions", 0)
            }
        }
        
        await self._broadcast(message)
        
    async def _broadcast(self, message: Dict[str, Any]):
        """Broadcast message to all connected clients"""
        if self.clients:
            message_str = json.dumps(message)
            
            # Send to all clients concurrently
            disconnected_clients = set()
            
            for client in self.clients:
                try:
                    await client.send(message_str)
                except websockets.exceptions.ConnectionClosed:
                    disconnected_clients.add(client)
                except Exception as e:
                    logger.error(f"Error broadcasting to client: {e}")
                    disconnected_clients.add(client)
            
            # Remove disconnected clients
            for client in disconnected_clients:
                await self.unregister_client(client)
                
    async def handle_client_message(self, websocket: WebSocketServerProtocol, message: str):
        """Handle incoming message from client"""
        try:
            data = json.loads(message)
            msg_type = data.get("type", "")
            
            if msg_type == "ping":
                # Respond to ping
                await websocket.send(json.dumps({"type": "pong"}))
                
            elif msg_type == "subscribe":
                # Handle subscription requests
                symbols = data.get("symbols", [])
                entities = data.get("entities", [])
                logger.info(f"Client subscribed to symbols: {symbols}, entities: {entities}")
                
            elif msg_type == "command":
                # Handle commands from frontend
                command = data.get("command", "")
                await self.handle_command(command, data.get("params", {}))
                
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON received: {message}")
        except Exception as e:
            logger.error(f"Error handling client message: {e}")
            
    async def handle_command(self, command: str, params: Dict[str, Any]):
        """Handle commands from frontend"""
        if command == "force_trade":
            # Trigger a manual trade
            logger.info(f"Manual trade requested: {params}")
            
        elif command == "update_config":
            # Update configuration
            logger.info(f"Config update requested: {params}")
            
        elif command == "get_history":
            # Send historical data
            logger.info(f"History requested: {params}")
            
    async def client_handler(self, websocket: WebSocketServerProtocol, path: str):
        """Handle client connections"""
        await self.register_client(websocket)
        
        try:
            async for message in websocket:
                await self.handle_client_message(websocket, message)
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            await self.unregister_client(websocket)
            
    async def start_server(self):
        """Start the WebSocket server"""
        logger.info(f"Starting WebSocket server on {self.host}:{self.port}")
        
        async with websockets.serve(self.client_handler, self.host, self.port):
            logger.info(f"WebSocket server running on ws://{self.host}:{self.port}")
            await asyncio.Future()  # Run forever

# Singleton instance
ws_server = NexusWebSocketServer()

async def run_websocket_server():
    """Run the WebSocket server"""
    server = NexusWebSocketServer()
    await server.start_server()

if __name__ == "__main__":
    asyncio.run(run_websocket_server())
