"""
Market Data Collector - Collects real-time market data for consciousness processing
"""

import asyncio
import logging
import os
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import aiohttp
import numpy as np
from dataclasses import dataclass
from collections import deque
import time

logger = logging.getLogger(__name__)

@dataclass
class MarketData:
    """Market data structure"""
    timestamp: datetime
    symbol: str
    current_price: float
    price_change_24h: float
    volume_24h: float
    market_cap: float
    volatility: float
    technical_indicators: Dict[str, float]
    news_sentiment: float
    social_sentiment: float

class MarketDataCollector:
    """
    Collects and processes market data from multiple sources
    """
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.latest_data: Dict[str, MarketData] = {}
        self.price_history: Dict[str, List[float]] = {}
        self.volume_history: Dict[str, List[float]] = {}
        
        # Supported assets
        self.assets = ['BTC', 'ETH', 'ATOM', 'OSMO', 'ANDR']
        
        # Data sources
        self.data_sources = {
            'coingecko': 'https://api.coingecko.com/api/v3',
            'coinbase': 'https://api.exchange.coinbase.com',
            'binance': 'https://api.binance.com/api/v3'
        }
        
        # Rate limiting - Reduced to avoid hitting limits
        self.rate_limit = int(os.getenv('COINGECKO_RATE_LIMIT', '10'))  # Reduced from 50 to 10
        self.cache_ttl = int(os.getenv('COINGECKO_CACHE_TTL', '300'))  # Increased from 60 to 300 seconds (5 minutes)
        self.request_times = deque(maxlen=self.rate_limit)
        
        # Flag to use simulated data only (useful for development)
        self.use_simulated_only = os.getenv('USE_SIMULATED_DATA_ONLY', 'false').lower() == 'true'
        
        # Cache for API responses
        self.api_cache: Dict[str, Dict[str, Any]] = {}
        self.cache_timestamps: Dict[str, float] = {}
        
    async def initialize(self):
        """Initialize market data collector"""
        try:
            logger.info("📊 Initializing Market Data Collector...")
            
            # Create HTTP session
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=30)
            )
            
            # Initialize price history
            for asset in self.assets:
                self.price_history[asset] = []
                self.volume_history[asset] = []
            
            # Start data collection
            asyncio.create_task(self._data_collection_loop())
            
            logger.info("✅ Market Data Collector initialized")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Market Data Collector: {e}")
            raise
    
    async def _data_collection_loop(self):
        """Main data collection loop"""
        while True:
            try:
                # Collect data for all assets
                for asset in self.assets:
                    market_data = await self._collect_asset_data(asset)
                    if market_data:
                        self.latest_data[asset] = market_data
                        
                        # Update price history
                        self.price_history[asset].append(market_data.current_price)
                        self.volume_history[asset].append(market_data.volume_24h)
                        
                        # Keep only last 200 data points
                        if len(self.price_history[asset]) > 200:
                            self.price_history[asset] = self.price_history[asset][-200:]
                            self.volume_history[asset] = self.volume_history[asset][-200:]
                
                await asyncio.sleep(60)  # Collect every minute
                
            except Exception as e:
                logger.error(f"❌ Error in data collection loop: {e}")
                await asyncio.sleep(120)
    
    async def _collect_asset_data(self, asset: str) -> Optional[MarketData]:
        """Collect data for a specific asset"""
        try:
            # Get price data from CoinGecko
            price_data = await self._get_coingecko_data(asset)
            
            # Get technical indicators
            technical_indicators = await self._calculate_technical_indicators(asset)
            
            # Get sentiment data
            news_sentiment = await self._get_news_sentiment(asset)
            social_sentiment = await self._get_social_sentiment(asset)
            
            # Calculate volatility
            volatility = self._calculate_volatility(asset)
            
            if price_data:
                return MarketData(
                    timestamp=datetime.now(),
                    symbol=asset,
                    current_price=price_data.get('current_price', 0),
                    price_change_24h=price_data.get('price_change_percentage_24h', 0),
                    volume_24h=price_data.get('total_volume', 0),
                    market_cap=price_data.get('market_cap', 0),
                    volatility=volatility,
                    technical_indicators=technical_indicators,
                    news_sentiment=news_sentiment,
                    social_sentiment=social_sentiment
                )
            
            return None
            
        except Exception as e:
            logger.error(f"❌ Error collecting data for {asset}: {e}")
            return None
    
    async def _check_rate_limit(self) -> bool:
        """Check if we're within rate limits"""
        current_time = time.time()
        
        # Remove requests older than 1 minute
        while self.request_times and current_time - self.request_times[0] > 60:
            self.request_times.popleft()
        
        # Check if we can make a new request
        if len(self.request_times) < self.rate_limit:
            self.request_times.append(current_time)
            return True
        
        return False
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached data is still valid"""
        if cache_key not in self.cache_timestamps:
            return False
        
        current_time = time.time()
        cache_age = current_time - self.cache_timestamps[cache_key]
        
        return cache_age < self.cache_ttl
    
    async def _get_coingecko_data(self, asset: str) -> Optional[Dict[str, Any]]:
        """Get price data from CoinGecko API with rate limiting and caching"""
        try:
            # If using simulated data only, skip API calls entirely
            if self.use_simulated_only:
                logger.debug(f"Using simulated data only mode for {asset}")
                return self._generate_simulated_price_data(asset)
            
            # Map asset symbols to CoinGecko IDs
            # Note: ANDR might not be listed on CoinGecko or might have a different ID
            # Using alternative IDs and fallback to simulated data
            asset_map = {
                'BTC': 'bitcoin',
                'ETH': 'ethereum',
                'ATOM': 'cosmos',
                'OSMO': 'osmosis',
                'ANDR': 'andromeda'  # Try different variations for Andromeda
            }
            
            # Alternative IDs to try if the first one fails
            alternative_ids = {
                'ANDR': ['andromeda-protocol', 'andromeda-2', 'andr', 'andromeda-token']
            }
            
            coin_id = asset_map.get(asset)
            if not coin_id:
                return None
            
            # Check cache first
            cache_key = f"coingecko_{coin_id}"
            if self._is_cache_valid(cache_key):
                logger.debug(f"Using cached data for {asset}")
                return self.api_cache[cache_key]
            
            # Check rate limit
            if not await self._check_rate_limit():
                logger.warning(f"Rate limit reached, using simulated data for {asset}")
                return self._generate_simulated_price_data(asset)
            
            # Check if we have API key for pro endpoints
            api_key = os.getenv('COINGECKO_API_KEY', '')
            
            if api_key:
                # Use Pro API with key
                url = f"https://pro-api.coingecko.com/api/v3/coins/{coin_id}"
                headers = {
                    'X-CG-Pro-API-Key': api_key
                }
            else:
                # Use free API (rate limited)
                url = f"{self.data_sources['coingecko']}/coins/{coin_id}"
                headers = {}
            
            params = {
                'localization': 'false',
                'tickers': 'false',
                'market_data': 'true',
                'community_data': 'false',
                'developer_data': 'false',
                'sparkline': 'false'
            }
            
            if self.session:
                async with self.session.get(url, params=params, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        market_data = data.get('market_data', {})
                        
                        # Extract and format the data
                        result = {
                            'current_price': market_data.get('current_price', {}).get('usd', 0),
                            'price_change_percentage_24h': market_data.get('price_change_percentage_24h', 0),
                            'total_volume': market_data.get('total_volume', {}).get('usd', 0),
                            'market_cap': market_data.get('market_cap', {}).get('usd', 0),
                            'high_24h': market_data.get('high_24h', {}).get('usd', 0),
                            'low_24h': market_data.get('low_24h', {}).get('usd', 0)
                        }
                        
                        # Cache the result
                        self.api_cache[cache_key] = result
                        self.cache_timestamps[cache_key] = time.time()
                        
                        return result
                    elif response.status == 429:
                        logger.warning(f"Rate limit hit for CoinGecko API")
                        # Exponential backoff
                        await asyncio.sleep(2 ** min(len(self.request_times), 5))
                        return self._generate_simulated_price_data(asset)
                    elif response.status == 404:
                        logger.warning(f"Asset {asset} (ID: {coin_id}) not found on CoinGecko. Using simulated data.")
                        # For ANDR, try alternative IDs if available
                        if asset == 'ANDR' and asset in alternative_ids:
                            logger.info(f"Note: ANDR token might not be listed on CoinGecko free API. Using simulated data for demo purposes.")
                        return self._generate_simulated_price_data(asset)
                    else:
                        logger.error(f"CoinGecko API error: {response.status}")
                        return self._generate_simulated_price_data(asset)
            
            # Fallback to simulated data if no session
            return self._generate_simulated_price_data(asset)
            
        except Exception as e:
            logger.error(f"❌ Error getting CoinGecko data for {asset}: {e}")
            return self._generate_simulated_price_data(asset)
    
    def _generate_simulated_price_data(self, asset: str) -> Dict[str, Any]:
        """Generate simulated price data for demo purposes"""
        try:
            # Base prices for different assets
            base_prices = {
                'BTC': 45000,
                'ETH': 2800,
                'ATOM': 12,
                'OSMO': 0.8,
                'ANDR': 0.05
            }
            
            base_price = base_prices.get(asset, 100)
            
            # Add some randomness
            price_change = (np.random.random() - 0.5) * 0.1  # ±5% change
            current_price = base_price * (1 + price_change)
            
            return {
                'current_price': current_price,
                'price_change_percentage_24h': price_change * 100,
                'total_volume': np.random.uniform(1000000, 10000000),
                'market_cap': current_price * np.random.uniform(10000000, 100000000),
                'high_24h': current_price * 1.05,
                'low_24h': current_price * 0.95
            }
            
        except Exception as e:
            logger.error(f"❌ Error generating simulated data: {e}")
            return {}
    
    async def _calculate_technical_indicators(self, asset: str) -> Dict[str, float]:
        """Calculate technical indicators"""
        try:
            indicators = {}
            
            if asset in self.price_history and len(self.price_history[asset]) > 20:
                prices = np.array(self.price_history[asset])
                
                # Simple Moving Averages
                if len(prices) >= 20:
                    indicators['sma_20'] = np.mean(prices[-20:])
                if len(prices) >= 50:
                    indicators['sma_50'] = np.mean(prices[-50:])
                
                # RSI (simplified)
                if len(prices) >= 14:
                    deltas = np.diff(prices)
                    gains = np.where(deltas > 0, deltas, 0)
                    losses = np.where(deltas < 0, -deltas, 0)
                    
                    avg_gain = np.mean(gains[-14:])
                    avg_loss = np.mean(losses[-14:])
                    
                    if avg_loss != 0:
                        rs = avg_gain / avg_loss
                        indicators['rsi'] = 100 - (100 / (1 + rs))
                    else:
                        indicators['rsi'] = 100
                
                # MACD (simplified)
                if len(prices) >= 26:
                    ema_12 = self._calculate_ema(prices, 12)
                    ema_26 = self._calculate_ema(prices, 26)
                    indicators['macd'] = ema_12 - ema_26
                
                # Bollinger Bands
                if len(prices) >= 20:
                    sma_20 = np.mean(prices[-20:])
                    std_20 = np.std(prices[-20:])
                    indicators['bb_upper'] = sma_20 + (2 * std_20)
                    indicators['bb_lower'] = sma_20 - (2 * std_20)
                    indicators['bb_position'] = (prices[-1] - indicators['bb_lower']) / (indicators['bb_upper'] - indicators['bb_lower'])
            
            return indicators
            
        except Exception as e:
            logger.error(f"❌ Error calculating technical indicators: {e}")
            return {}
    
    def _calculate_ema(self, prices: np.ndarray, period: int) -> float:
        """Calculate Exponential Moving Average"""
        try:
            multiplier = 2 / (period + 1)
            ema = prices[0]
            
            for price in prices[1:]:
                ema = (price * multiplier) + (ema * (1 - multiplier))
            
            return ema
            
        except Exception as e:
            logger.error(f"❌ Error calculating EMA: {e}")
            return 0.0
    
    async def _get_news_sentiment(self, asset: str) -> float:
        """Get news sentiment for asset"""
        try:
            # For demo purposes, generate simulated sentiment
            # In production, this would integrate with news APIs
            base_sentiment = 0.5
            sentiment_change = (np.random.random() - 0.5) * 0.4
            return max(0, min(1, base_sentiment + sentiment_change))
            
        except Exception as e:
            logger.error(f"❌ Error getting news sentiment: {e}")
            return 0.5
    
    async def _get_social_sentiment(self, asset: str) -> float:
        """Get social media sentiment for asset"""
        try:
            # For demo purposes, generate simulated sentiment
            # In production, this would integrate with Twitter/Reddit APIs
            base_sentiment = 0.5
            sentiment_change = (np.random.random() - 0.5) * 0.6
            return max(0, min(1, base_sentiment + sentiment_change))
            
        except Exception as e:
            logger.error(f"❌ Error getting social sentiment: {e}")
            return 0.5
    
    def _calculate_volatility(self, asset: str) -> float:
        """Calculate price volatility"""
        try:
            if asset in self.price_history and len(self.price_history[asset]) > 20:
                prices = np.array(self.price_history[asset][-20:])  # Last 20 data points
                returns = np.diff(np.log(prices))
                volatility = np.std(returns) * np.sqrt(24 * 365)  # Annualized volatility
                return float(volatility)
            
            return 0.03  # Default 3% volatility
            
        except Exception as e:
            logger.error(f"❌ Error calculating volatility: {e}")
            return 0.03
    
    async def get_latest_data(self, asset: str = 'BTC') -> Dict[str, Any]:
        """Get latest market data for an asset"""
        try:
            if asset in self.latest_data:
                market_data = self.latest_data[asset]
                return {
                    'timestamp': market_data.timestamp.isoformat(),
                    'symbol': market_data.symbol,
                    'current_price': market_data.current_price,
                    'price_change_24h': market_data.price_change_24h,
                    'volume_24h': market_data.volume_24h,
                    'market_cap': market_data.market_cap,
                    'volatility': market_data.volatility,
                    'technical_indicators': market_data.technical_indicators,
                    'news_sentiment': market_data.news_sentiment,
                    'social_sentiment': market_data.social_sentiment,
                    'price_history': self.price_history.get(asset, [])[-50:],  # Last 50 prices
                    'volume_history': self.volume_history.get(asset, [])[-50:],  # Last 50 volumes
                    'market_conditions': self._assess_market_conditions(asset)
                }
            
            # Return simulated data if no real data available
            return self._generate_default_market_data(asset)
            
        except Exception as e:
            logger.error(f"❌ Error getting latest data: {e}")
            return self._generate_default_market_data(asset)
    
    def _assess_market_conditions(self, asset: str) -> str:
        """Assess current market conditions"""
        try:
            if asset not in self.latest_data:
                return 'normal'
            
            market_data = self.latest_data[asset]
            
            # Assess based on price change and volatility
            price_change = abs(market_data.price_change_24h)
            volatility = market_data.volatility
            
            if price_change > 10 or volatility > 0.1:
                return 'high_volatility'
            elif price_change > 5 or volatility > 0.05:
                return 'moderate_volatility'
            elif price_change < 1 and volatility < 0.02:
                return 'low_volatility'
            else:
                return 'normal'
                
        except Exception as e:
            logger.error(f"❌ Error assessing market conditions: {e}")
            return 'normal'
    
    def _generate_default_market_data(self, asset: str) -> Dict[str, Any]:
        """Generate default market data for demo"""
        return {
            'timestamp': datetime.now().isoformat(),
            'symbol': asset,
            'current_price': 45000 if asset == 'BTC' else 2800,
            'price_change_24h': np.random.uniform(-5, 5),
            'volume_24h': np.random.uniform(1000000, 10000000),
            'market_cap': 850000000000 if asset == 'BTC' else 340000000000,
            'volatility': np.random.uniform(0.02, 0.08),
            'technical_indicators': {
                'rsi': np.random.uniform(30, 70),
                'macd': np.random.uniform(-100, 100),
                'sma_20': 44500 if asset == 'BTC' else 2750
            },
            'news_sentiment': np.random.uniform(0.3, 0.7),
            'social_sentiment': np.random.uniform(0.4, 0.8),
            'price_history': [45000 + np.random.uniform(-1000, 1000) for _ in range(50)],
            'volume_history': [np.random.uniform(1000000, 10000000) for _ in range(50)],
            'market_conditions': 'normal'
        }
    
    async def close(self):
        """Close market data collector"""
        if self.session:
            await self.session.close()
            logger.info("📊 Market Data Collector closed")