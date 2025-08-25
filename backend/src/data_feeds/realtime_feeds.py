"""
Real-time Data Feed Integration
Connects to multiple data sources with automatic fallback
"""

import asyncio
import aiohttp
import websockets
import logging
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import json
import numpy as np
from collections import deque
import ccxt.async_support as ccxt

logger = logging.getLogger(__name__)

class DataSource(Enum):
    """Available data sources"""
    CHAINLINK = "chainlink"
    GRAPH = "thegraph"
    ALCHEMY = "alchemy"
    INFURA = "infura"
    QUICKNODE = "quicknode"
    BINANCE = "binance"
    COINBASE = "coinbase"
    UNISWAP = "uniswap"
    COINGECKO = "coingecko"
    CRYPTOCOMPARE = "cryptocompare"

@dataclass
class PriceData:
    """Price data structure"""
    source: str
    pair: str
    price: float
    volume: float
    timestamp: datetime
    bid: Optional[float] = None
    ask: Optional[float] = None
    liquidity: Optional[float] = None

class RealtimeDataFeeds:
    """
    Manages real-time data feeds from multiple sources
    """
    
    def __init__(self):
        self.sources = {}
        self.active_feeds = {}
        self.price_cache = {}
        self.callbacks = []
        self.is_running = False
        self.fallback_order = []
        
        # Initialize data sources
        self._initialize_sources()
        
        # Price aggregation buffer
        self.price_buffer = deque(maxlen=1000)
        
        # Connection health tracking
        self.connection_health = {}
        
    def _initialize_sources(self):
        """Initialize data source configurations"""
        
        # Chainlink Price Feeds
        self.sources[DataSource.CHAINLINK] = {
            'type': 'oracle',
            'endpoint': 'https://api.chain.link/v1/ethereum/mainnet',
            'api_key': os.getenv('CHAINLINK_API_KEY'),
            'priority': 1,
            'rate_limit': 100,  # requests per minute
            'supported_pairs': ['ETH/USD', 'BTC/USD', 'LINK/USD']
        }
        
        # The Graph Protocol
        self.sources[DataSource.GRAPH] = {
            'type': 'graphql',
            'endpoint': 'https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3',
            'api_key': os.getenv('GRAPH_API_KEY'),
            'priority': 2,
            'rate_limit': 1000,
            'supported_pairs': 'all'
        }
        
        # Alchemy Enhanced APIs
        self.sources[DataSource.ALCHEMY] = {
            'type': 'rpc',
            'endpoint': f"https://eth-mainnet.g.alchemy.com/v2/{os.getenv('ALCHEMY_API_KEY')}",
            'websocket': f"wss://eth-mainnet.g.alchemy.com/v2/{os.getenv('ALCHEMY_API_KEY')}",
            'priority': 1,
            'rate_limit': 3000,
            'supported_pairs': 'all'
        }
        
        # Infura
        self.sources[DataSource.INFURA] = {
            'type': 'rpc',
            'endpoint': f"https://mainnet.infura.io/v3/{os.getenv('INFURA_API_KEY')}",
            'websocket': f"wss://mainnet.infura.io/ws/v3/{os.getenv('INFURA_API_KEY')}",
            'priority': 2,
            'rate_limit': 100000,  # per day
            'supported_pairs': 'all'
        }
        
        # QuickNode
        self.sources[DataSource.QUICKNODE] = {
            'type': 'rpc',
            'endpoint': os.getenv('QUICKNODE_ENDPOINT'),
            'websocket': os.getenv('QUICKNODE_WSS'),
            'priority': 3,
            'rate_limit': 'unlimited',
            'supported_pairs': 'all'
        }
        
        # Binance
        self.sources[DataSource.BINANCE] = {
            'type': 'exchange',
            'rest_endpoint': 'https://api.binance.com/api/v3',
            'websocket': 'wss://stream.binance.com:9443/ws',
            'priority': 1,
            'rate_limit': 1200,
            'supported_pairs': 'all'
        }
        
        # Coinbase
        self.sources[DataSource.COINBASE] = {
            'type': 'exchange',
            'rest_endpoint': 'https://api.exchange.coinbase.com',
            'websocket': 'wss://ws-feed.exchange.coinbase.com',
            'priority': 1,
            'rate_limit': 10,  # per second
            'supported_pairs': 'all'
        }
        
        # CoinGecko
        self.sources[DataSource.COINGECKO] = {
            'type': 'aggregator',
            'endpoint': 'https://api.coingecko.com/api/v3',
            'api_key': os.getenv('COINGECKO_API_KEY'),
            'priority': 3,
            'rate_limit': 50,  # per minute
            'supported_pairs': 'all'
        }
        
        # Set fallback order
        self.fallback_order = [
            DataSource.CHAINLINK,
            DataSource.ALCHEMY,
            DataSource.BINANCE,
            DataSource.COINBASE,
            DataSource.GRAPH,
            DataSource.INFURA,
            DataSource.QUICKNODE,
            DataSource.COINGECKO
        ]
    
    async def start(self):
        """Start real-time data feeds"""
        self.is_running = True
        logger.info("Starting real-time data feeds")
        
        # Start primary feeds
        tasks = []
        for source in self.fallback_order[:3]:  # Start top 3 sources
            if self._is_source_configured(source):
                tasks.append(self._start_feed(source))
        
        # Start health monitor
        tasks.append(self._monitor_health())
        
        # Start aggregator
        tasks.append(self._aggregate_prices())
        
        await asyncio.gather(*tasks, return_exceptions=True)
    
    async def stop(self):
        """Stop all data feeds"""
        self.is_running = False
        
        # Close all active feeds
        for source, feed in self.active_feeds.items():
            try:
                if hasattr(feed, 'close'):
                    await feed.close()
            except Exception as e:
                logger.error(f"Error closing feed {source}: {e}")
        
        logger.info("Real-time data feeds stopped")
    
    def _is_source_configured(self, source: DataSource) -> bool:
        """Check if a data source is properly configured"""
        config = self.sources.get(source)
        if not config:
            return False
        
        # Check for required API keys
        if 'api_key' in config and not config['api_key']:
            return False
        
        if 'endpoint' in config and not config['endpoint']:
            return False
        
        return True
    
    async def _start_feed(self, source: DataSource):
        """Start a specific data feed"""
        try:
            config = self.sources[source]
            
            if config['type'] == 'exchange':
                await self._start_exchange_feed(source, config)
            elif config['type'] == 'oracle':
                await self._start_oracle_feed(source, config)
            elif config['type'] == 'rpc':
                await self._start_rpc_feed(source, config)
            elif config['type'] == 'graphql':
                await self._start_graph_feed(source, config)
            elif config['type'] == 'aggregator':
                await self._start_aggregator_feed(source, config)
            
            self.connection_health[source] = {
                'status': 'connected',
                'last_update': datetime.now(),
                'error_count': 0
            }
            
            logger.info(f"Started feed: {source.value}")
            
        except Exception as e:
            logger.error(f"Failed to start feed {source.value}: {e}")
            self.connection_health[source] = {
                'status': 'error',
                'last_update': datetime.now(),
                'error_count': 1,
                'error': str(e)
            }
            
            # Try fallback
            await self._handle_feed_failure(source)
    
    async def _start_exchange_feed(self, source: DataSource, config: Dict):
        """Start exchange WebSocket feed"""
        if source == DataSource.BINANCE:
            await self._start_binance_feed(config)
        elif source == DataSource.COINBASE:
            await self._start_coinbase_feed(config)
    
    async def _start_binance_feed(self, config: Dict):
        """Connect to Binance WebSocket"""
        try:
            # Subscribe to multiple streams
            streams = [
                'ethusdt@ticker',
                'btcusdt@ticker',
                'ethusdt@depth20',
                'btcusdt@depth20'
            ]
            
            url = f"{config['websocket']}/{'/'.join(streams)}"
            
            async with websockets.connect(url) as websocket:
                self.active_feeds[DataSource.BINANCE] = websocket
                
                while self.is_running:
                    try:
                        message = await asyncio.wait_for(
                            websocket.recv(), 
                            timeout=30
                        )
                        
                        data = json.loads(message)
                        await self._process_binance_data(data)
                        
                    except asyncio.TimeoutError:
                        # Send ping to keep connection alive
                        await websocket.ping()
                    except Exception as e:
                        logger.error(f"Binance feed error: {e}")
                        break
                        
        except Exception as e:
            logger.error(f"Failed to connect to Binance: {e}")
            raise
    
    async def _start_coinbase_feed(self, config: Dict):
        """Connect to Coinbase WebSocket"""
        try:
            async with websockets.connect(config['websocket']) as websocket:
                # Subscribe to ticker channel
                subscribe_message = {
                    "type": "subscribe",
                    "product_ids": ["ETH-USD", "BTC-USD"],
                    "channels": ["ticker", "level2"]
                }
                
                await websocket.send(json.dumps(subscribe_message))
                self.active_feeds[DataSource.COINBASE] = websocket
                
                while self.is_running:
                    try:
                        message = await asyncio.wait_for(
                            websocket.recv(),
                            timeout=30
                        )
                        
                        data = json.loads(message)
                        await self._process_coinbase_data(data)
                        
                    except asyncio.TimeoutError:
                        await websocket.ping()
                    except Exception as e:
                        logger.error(f"Coinbase feed error: {e}")
                        break
                        
        except Exception as e:
            logger.error(f"Failed to connect to Coinbase: {e}")
            raise
    
    async def _start_oracle_feed(self, source: DataSource, config: Dict):
        """Start oracle price feed (Chainlink)"""
        while self.is_running:
            try:
                async with aiohttp.ClientSession() as session:
                    headers = {'X-API-Key': config['api_key']} if config['api_key'] else {}
                    
                    for pair in config['supported_pairs']:
                        url = f"{config['endpoint']}/price/{pair}"
                        
                        async with session.get(url, headers=headers) as response:
                            if response.status == 200:
                                data = await response.json()
                                
                                price_data = PriceData(
                                    source=source.value,
                                    pair=pair,
                                    price=float(data['price']),
                                    volume=0,  # Oracles don't provide volume
                                    timestamp=datetime.now()
                                )
                                
                                await self._update_price(price_data)
                
                await asyncio.sleep(60)  # Update every minute
                
            except Exception as e:
                logger.error(f"Oracle feed error: {e}")
                await asyncio.sleep(60)
    
    async def _start_rpc_feed(self, source: DataSource, config: Dict):
        """Start RPC-based price feed"""
        # This would connect to on-chain DEX contracts
        # Simplified for demonstration
        logger.info(f"RPC feed {source.value} started (simplified mode)")
    
    async def _start_graph_feed(self, source: DataSource, config: Dict):
        """Start Graph Protocol feed"""
        while self.is_running:
            try:
                async with aiohttp.ClientSession() as session:
                    # GraphQL query for pool data
                    query = """
                    {
                        pools(first: 10, orderBy: totalValueLockedUSD, orderDirection: desc) {
                            id
                            token0 { symbol, name }
                            token1 { symbol, name }
                            token0Price
                            token1Price
                            totalValueLockedUSD
                            volumeUSD
                        }
                    }
                    """
                    
                    async with session.post(
                        config['endpoint'],
                        json={'query': query}
                    ) as response:
                        if response.status == 200:
                            data = await response.json()
                            await self._process_graph_data(data)
                
                await asyncio.sleep(30)  # Update every 30 seconds
                
            except Exception as e:
                logger.error(f"Graph feed error: {e}")
                await asyncio.sleep(60)
    
    async def _start_aggregator_feed(self, source: DataSource, config: Dict):
        """Start aggregator feed (CoinGecko)"""
        while self.is_running:
            try:
                async with aiohttp.ClientSession() as session:
                    # Get prices for multiple coins
                    url = f"{config['endpoint']}/simple/price"
                    params = {
                        'ids': 'ethereum,bitcoin,chainlink',
                        'vs_currencies': 'usd',
                        'include_24hr_vol': 'true',
                        'include_last_updated_at': 'true'
                    }
                    
                    headers = {'X-API-Key': config['api_key']} if config['api_key'] else {}
                    
                    async with session.get(url, params=params, headers=headers) as response:
                        if response.status == 200:
                            data = await response.json()
                            await self._process_aggregator_data(source, data)
                
                await asyncio.sleep(60)  # Rate limit friendly
                
            except Exception as e:
                logger.error(f"Aggregator feed error: {e}")
                await asyncio.sleep(60)
    
    async def _process_binance_data(self, data: Dict):
        """Process Binance WebSocket data"""
        if 'e' in data:
            if data['e'] == '24hrTicker':
                price_data = PriceData(
                    source=DataSource.BINANCE.value,
                    pair=data['s'],
                    price=float(data['c']),
                    volume=float(data['v']),
                    timestamp=datetime.fromtimestamp(data['E'] / 1000),
                    bid=float(data['b']),
                    ask=float(data['a'])
                )
                await self._update_price(price_data)
    
    async def _process_coinbase_data(self, data: Dict):
        """Process Coinbase WebSocket data"""
        if data.get('type') == 'ticker':
            price_data = PriceData(
                source=DataSource.COINBASE.value,
                pair=data['product_id'],
                price=float(data['price']),
                volume=float(data['volume_24h']),
                timestamp=datetime.fromisoformat(data['time'].replace('Z', '+00:00')),
                bid=float(data['best_bid']),
                ask=float(data['best_ask'])
            )
            await self._update_price(price_data)
    
    async def _process_graph_data(self, data: Dict):
        """Process Graph Protocol data"""
        if 'data' in data and 'pools' in data['data']:
            for pool in data['data']['pools']:
                # Convert pool data to price data
                pair = f"{pool['token0']['symbol']}/{pool['token1']['symbol']}"
                
                price_data = PriceData(
                    source=DataSource.GRAPH.value,
                    pair=pair,
                    price=float(pool['token0Price']),
                    volume=float(pool['volumeUSD']),
                    timestamp=datetime.now(),
                    liquidity=float(pool['totalValueLockedUSD'])
                )
                await self._update_price(price_data)
    
    async def _process_aggregator_data(self, source: DataSource, data: Dict):
        """Process aggregator data"""
        for coin, info in data.items():
            price_data = PriceData(
                source=source.value,
                pair=f"{coin.upper()}/USD",
                price=info['usd'],
                volume=info.get('usd_24h_vol', 0),
                timestamp=datetime.fromtimestamp(info.get('last_updated_at', datetime.now().timestamp()))
            )
            await self._update_price(price_data)
    
    async def _update_price(self, price_data: PriceData):
        """Update price cache and notify callbacks"""
        # Update cache
        if price_data.pair not in self.price_cache:
            self.price_cache[price_data.pair] = {}
        
        self.price_cache[price_data.pair][price_data.source] = price_data
        
        # Add to buffer
        self.price_buffer.append(price_data)
        
        # Update connection health
        if price_data.source in [s.value for s in DataSource]:
            source_enum = DataSource(price_data.source)
            if source_enum in self.connection_health:
                self.connection_health[source_enum]['last_update'] = datetime.now()
                self.connection_health[source_enum]['status'] = 'connected'
        
        # Notify callbacks
        for callback in self.callbacks:
            try:
                await callback(price_data)
            except Exception as e:
                logger.error(f"Callback error: {e}")
    
    async def _aggregate_prices(self):
        """Aggregate prices from multiple sources"""
        while self.is_running:
            try:
                aggregated = {}
                
                for pair, sources in self.price_cache.items():
                    if sources:
                        # Get all prices for this pair
                        prices = [s.price for s in sources.values()]
                        volumes = [s.volume for s in sources.values() if s.volume]
                        
                        # Calculate weighted average if volumes available
                        if volumes and len(volumes) == len(prices):
                            total_volume = sum(volumes)
                            if total_volume > 0:
                                weighted_price = sum(p * v for p, v in zip(prices, volumes)) / total_volume
                            else:
                                weighted_price = np.mean(prices)
                        else:
                            weighted_price = np.mean(prices)
                        
                        aggregated[pair] = {
                            'price': weighted_price,
                            'sources': len(sources),
                            'min_price': min(prices),
                            'max_price': max(prices),
                            'spread': max(prices) - min(prices),
                            'timestamp': datetime.now()
                        }
                
                # Store aggregated prices
                self.aggregated_prices = aggregated
                
                await asyncio.sleep(1)  # Aggregate every second
                
            except Exception as e:
                logger.error(f"Aggregation error: {e}")
                await asyncio.sleep(1)
    
    async def _monitor_health(self):
        """Monitor connection health and handle failures"""
        while self.is_running:
            try:
                for source, health in self.connection_health.items():
                    # Check for stale connections
                    if health['status'] == 'connected':
                        last_update = health['last_update']
                        if datetime.now() - last_update > timedelta(minutes=5):
                            logger.warning(f"Feed {source.value} appears stale")
                            health['status'] = 'stale'
                            await self._handle_feed_failure(source)
                    
                    # Check for persistent errors
                    elif health['status'] == 'error':
                        if health['error_count'] < 3:
                            # Retry connection
                            logger.info(f"Retrying feed {source.value}")
                            await self._start_feed(source)
                        else:
                            # Move to next fallback
                            await self._handle_feed_failure(source)
                
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                logger.error(f"Health monitor error: {e}")
                await asyncio.sleep(30)
    
    async def _handle_feed_failure(self, failed_source: DataSource):
        """Handle feed failure by activating fallback"""
        logger.warning(f"Handling failure for {failed_source.value}")
        
        # Find next available source
        current_index = self.fallback_order.index(failed_source)
        
        for i in range(current_index + 1, len(self.fallback_order)):
            fallback_source = self.fallback_order[i]
            
            if self._is_source_configured(fallback_source):
                if fallback_source not in self.active_feeds:
                    logger.info(f"Activating fallback: {fallback_source.value}")
                    await self._start_feed(fallback_source)
                    break
    
    def add_callback(self, callback: Callable):
        """Add a callback for price updates"""
        self.callbacks.append(callback)
    
    def get_price(self, pair: str, source: str = None) -> Optional[float]:
        """Get current price for a pair"""
        if source:
            return self.price_cache.get(pair, {}).get(source, {}).get('price')
        else:
            # Return aggregated price
            return self.aggregated_prices.get(pair, {}).get('price')
    
    def get_all_prices(self, pair: str) -> Dict[str, float]:
        """Get prices from all sources for a pair"""
        return {
            source: data.price 
            for source, data in self.price_cache.get(pair, {}).items()
        }
    
    def get_connection_status(self) -> Dict[str, Any]:
        """Get connection status for all feeds"""
        return {
            source.value: {
                'status': health['status'],
                'last_update': health['last_update'].isoformat() if health['last_update'] else None,
                'error_count': health.get('error_count', 0)
            }
            for source, health in self.connection_health.items()
        }


# Singleton instance
import os
realtime_feeds = RealtimeDataFeeds()
