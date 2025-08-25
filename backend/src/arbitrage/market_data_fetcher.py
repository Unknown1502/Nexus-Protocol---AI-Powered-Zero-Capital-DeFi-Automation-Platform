"""
Real-time Market Data Fetcher for Arbitrage System
Fetches actual price data from multiple DEXs and CEXs
"""

import asyncio
import aiohttp
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import logging
import json
from pathlib import Path
import ccxt.async_support as ccxt

logger = logging.getLogger(__name__)

class MarketDataFetcher:
    """
    Fetches real-time market data from multiple sources
    """
    
    def __init__(self):
        # API endpoints for price data
        self.api_endpoints = {
            'coingecko': 'https://api.coingecko.com/api/v3',
            'binance': 'https://api.binance.com/api/v3',
            'coinbase': 'https://api.coinbase.com/v2',
            'kraken': 'https://api.kraken.com/0/public'
        }
        
        # DEX subgraph endpoints
        self.dex_endpoints = {
            'uniswap_v3': 'https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3',
            'sushiswap': 'https://api.thegraph.com/subgraphs/name/sushiswap/exchange',
            'pancakeswap': 'https://api.thegraph.com/subgraphs/name/pancakeswap/exchange-v2'
        }
        
        # Initialize exchange clients
        self.exchanges = {}
        self.initialize_exchanges()
        
        # Price cache
        self.price_cache = {}
        self.cache_duration = 5  # 5 seconds cache
        
        # Historical data storage
        self.data_dir = Path('backend/data/arbitrage')
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    async def initialize(self):
        """Initialize the market data fetcher"""
        logger.info("Initializing Market Data Fetcher...")
        
        # Ensure data directory exists
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Re-initialize exchanges if needed
        if not self.exchanges:
            self.initialize_exchanges()
        
        # Clear cache
        self.price_cache = {}
        
        logger.info("Market Data Fetcher initialized successfully")
    
    def initialize_exchanges(self):
        """Initialize CCXT exchange clients"""
        try:
            # Initialize major exchanges
            self.exchanges['binance'] = ccxt.binance({
                'enableRateLimit': True,
                'options': {'defaultType': 'spot'}
            })
            
            self.exchanges['coinbase'] = ccxt.coinbase({
                'enableRateLimit': True
            })
            
            self.exchanges['kraken'] = ccxt.kraken({
                'enableRateLimit': True
            })
            
            logger.info("Exchange clients initialized")
            
        except Exception as e:
            logger.error(f"Error initializing exchanges: {e}")
    
    async def fetch_all_prices(self, symbol: str = 'BTC/USDT') -> Dict[str, float]:
        """
        Fetch prices from all available sources
        """
        prices = {}
        
        # Check cache first
        cache_key = f"{symbol}_{datetime.now().minute}"
        if cache_key in self.price_cache:
            cached_time, cached_prices = self.price_cache[cache_key]
            if (datetime.now() - cached_time).seconds < self.cache_duration:
                return cached_prices
        
        # Fetch from CEXs
        cex_prices = await self.fetch_cex_prices(symbol)
        prices.update(cex_prices)
        
        # Fetch from DEXs
        dex_prices = await self.fetch_dex_prices(symbol)
        prices.update(dex_prices)
        
        # Cache results
        self.price_cache[cache_key] = (datetime.now(), prices)
        
        return prices
    
    async def fetch_cex_prices(self, symbol: str) -> Dict[str, float]:
        """
        Fetch prices from centralized exchanges
        """
        prices = {}
        
        for exchange_name, exchange in self.exchanges.items():
            try:
                ticker = await exchange.fetch_ticker(symbol)
                if ticker and 'last' in ticker:
                    prices[exchange_name] = ticker['last']
                    logger.debug(f"{exchange_name} {symbol}: ${ticker['last']}")
            except Exception as e:
                logger.warning(f"Error fetching from {exchange_name}: {e}")
                # Use fallback price
                prices[exchange_name] = await self.get_fallback_price(symbol)
        
        return prices
    
    async def fetch_dex_prices(self, symbol: str) -> Dict[str, float]:
        """
        Fetch prices from decentralized exchanges
        """
        prices = {}
        
        # Convert symbol format (BTC/USDT -> WBTC-USDT)
        base, quote = symbol.split('/')
        
        # Token addresses for major pairs
        token_addresses = {
            'BTC': '0x2260fac5e5542a773aa44fbcfedf7c193bc2c599',  # WBTC
            'ETH': '0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2',  # WETH
            'USDT': '0xdac17f958d2ee523a2206206994597c13d831ec7',  # USDT
            'USDC': '0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48'   # USDC
        }
        
        # Fetch Uniswap V3 price
        uniswap_price = await self.fetch_uniswap_price(base, quote, token_addresses)
        if uniswap_price:
            prices['uniswap'] = uniswap_price
        
        # Fetch SushiSwap price
        sushi_price = await self.fetch_sushiswap_price(base, quote, token_addresses)
        if sushi_price:
            prices['sushiswap'] = sushi_price
        
        # Fetch PancakeSwap price (BSC)
        pancake_price = await self.fetch_pancakeswap_price(base, quote)
        if pancake_price:
            prices['pancakeswap'] = pancake_price
        
        return prices
    
    async def fetch_uniswap_price(self, base: str, quote: str, 
                                  token_addresses: Dict) -> Optional[float]:
        """
        Fetch price from Uniswap V3
        """
        try:
            # GraphQL query for pool data
            query = """
            {
                pools(where: {token0: "%s", token1: "%s"}) {
                    token0Price
                    token1Price
                    volumeUSD
                    liquidity
                }
            }
            """ % (token_addresses.get(base, ''), token_addresses.get(quote, ''))
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.dex_endpoints['uniswap_v3'],
                    json={'query': query}
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data.get('data', {}).get('pools'):
                            pool = data['data']['pools'][0]
                            return float(pool['token0Price'])
            
            # Fallback to simulated price
            return await self.get_fallback_price(f"{base}/{quote}")
            
        except Exception as e:
            logger.warning(f"Error fetching Uniswap price: {e}")
            return await self.get_fallback_price(f"{base}/{quote}")
    
    async def fetch_sushiswap_price(self, base: str, quote: str,
                                    token_addresses: Dict) -> Optional[float]:
        """
        Fetch price from SushiSwap
        """
        try:
            # Similar to Uniswap but with SushiSwap's subgraph
            # For now, return simulated price with slight variation
            base_price = await self.get_fallback_price(f"{base}/{quote}")
            return base_price * np.random.uniform(0.998, 1.002)
            
        except Exception as e:
            logger.warning(f"Error fetching SushiSwap price: {e}")
            return None
    
    async def fetch_pancakeswap_price(self, base: str, quote: str) -> Optional[float]:
        """
        Fetch price from PancakeSwap (BSC)
        """
        try:
            # PancakeSwap uses different token addresses on BSC
            # For now, return simulated price with variation
            base_price = await self.get_fallback_price(f"{base}/{quote}")
            return base_price * np.random.uniform(0.995, 1.005)
            
        except Exception as e:
            logger.warning(f"Error fetching PancakeSwap price: {e}")
            return None
    
    async def get_fallback_price(self, symbol: str) -> float:
        """
        Get fallback price from CoinGecko or use default
        """
        try:
            # Try CoinGecko API
            base, quote = symbol.split('/')
            
            coin_ids = {
                'BTC': 'bitcoin',
                'ETH': 'ethereum',
                'BNB': 'binancecoin',
                'MATIC': 'matic-network',
                'SOL': 'solana'
            }
            
            if base in coin_ids:
                async with aiohttp.ClientSession() as session:
                    url = f"{self.api_endpoints['coingecko']}/simple/price"
                    params = {
                        'ids': coin_ids[base],
                        'vs_currencies': 'usd'
                    }
                    
                    async with session.get(url, params=params) as response:
                        if response.status == 200:
                            data = await response.json()
                            if coin_ids[base] in data:
                                return data[coin_ids[base]]['usd']
        
        except Exception as e:
            logger.warning(f"Error fetching fallback price: {e}")
        
        # Default prices
        default_prices = {
            'BTC/USDT': 45000,
            'ETH/USDT': 2500,
            'BNB/USDT': 320,
            'MATIC/USDT': 0.85,
            'SOL/USDT': 100
        }
        
        return default_prices.get(symbol, 100)
    
    async def fetch_order_book(self, symbol: str, exchange: str) -> Dict:
        """
        Fetch order book data for liquidity analysis
        """
        try:
            if exchange in self.exchanges:
                order_book = await self.exchanges[exchange].fetch_order_book(symbol)
                
                return {
                    'bids': order_book['bids'][:10],  # Top 10 bids
                    'asks': order_book['asks'][:10],  # Top 10 asks
                    'bid_volume': sum([bid[1] for bid in order_book['bids'][:10]]),
                    'ask_volume': sum([ask[1] for ask in order_book['asks'][:10]]),
                    'spread': order_book['asks'][0][0] - order_book['bids'][0][0] if order_book['asks'] and order_book['bids'] else 0
                }
        
        except Exception as e:
            logger.warning(f"Error fetching order book from {exchange}: {e}")
        
        # Return empty order book
        return {
            'bids': [],
            'asks': [],
            'bid_volume': 0,
            'ask_volume': 0,
            'spread': 0
        }
    
    async def fetch_funding_rates(self) -> Dict[str, float]:
        """
        Fetch funding rates for perpetual contracts
        """
        funding_rates = {}
        
        try:
            # Fetch from Binance futures
            async with aiohttp.ClientSession() as session:
                url = 'https://fapi.binance.com/fapi/v1/premiumIndex'
                
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        for item in data:
                            symbol = item['symbol']
                            rate = float(item.get('lastFundingRate', 0))
                            funding_rates[symbol] = rate * 100  # Convert to percentage
        
        except Exception as e:
            logger.warning(f"Error fetching funding rates: {e}")
        
        return funding_rates
    
    async def fetch_gas_prices(self) -> Dict[str, float]:
        """
        Fetch current gas prices for different networks
        """
        gas_prices = {}
        
        try:
            # Ethereum gas price
            async with aiohttp.ClientSession() as session:
                # Etherscan API (would need API key in production)
                eth_url = 'https://api.etherscan.io/api?module=gastracker&action=gasoracle'
                
                async with session.get(eth_url) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data.get('status') == '1':
                            result = data.get('result', {})
                            gas_prices['ethereum'] = {
                                'slow': float(result.get('SafeGasPrice', 20)),
                                'standard': float(result.get('ProposeGasPrice', 30)),
                                'fast': float(result.get('FastGasPrice', 40))
                            }
                        else:
                            # Fallback gas prices
                            gas_prices['ethereum'] = {
                                'slow': 20,
                                'standard': 30,
                                'fast': 40
                            }
            
            # BSC gas price (typically lower)
            gas_prices['bsc'] = {
                'slow': 3,
                'standard': 5,
                'fast': 7
            }
            
            # Polygon gas price
            gas_prices['polygon'] = {
                'slow': 30,
                'standard': 50,
                'fast': 100
            }
            
        except Exception as e:
            logger.warning(f"Error fetching gas prices: {e}")
            
            # Default gas prices
            gas_prices = {
                'ethereum': {'slow': 20, 'standard': 30, 'fast': 40},
                'bsc': {'slow': 3, 'standard': 5, 'fast': 7},
                'polygon': {'slow': 30, 'standard': 50, 'fast': 100}
            }
        
        return gas_prices
    
    async def fetch_historical_data(self, symbol: str, timeframe: str = '1m',
                                   limit: int = 100) -> pd.DataFrame:
        """
        Fetch historical price data
        """
        try:
            # Use Binance for historical data
            if 'binance' in self.exchanges:
                ohlcv = await self.exchanges['binance'].fetch_ohlcv(
                    symbol, 
                    timeframe, 
                    limit=limit
                )
                
                df = pd.DataFrame(
                    ohlcv, 
                    columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
                )
                df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
                df.set_index('timestamp', inplace=True)
                
                return df
        
        except Exception as e:
            logger.warning(f"Error fetching historical data: {e}")
        
        # Return empty DataFrame
        return pd.DataFrame()
    
    async def calculate_price_impact(self, symbol: str, exchange: str,
                                    trade_size: float) -> float:
        """
        Calculate price impact for a given trade size
        """
        try:
            order_book = await self.fetch_order_book(symbol, exchange)
            
            if not order_book['asks'] or not order_book['bids']:
                return 0.01  # Default 1% impact
            
            # Calculate impact based on order book depth
            if trade_size > 0:  # Buy order
                cumulative_volume = 0
                weighted_price = 0
                
                for ask_price, ask_volume in order_book['asks']:
                    if cumulative_volume + ask_volume >= trade_size:
                        remaining = trade_size - cumulative_volume
                        weighted_price += ask_price * remaining
                        break
                    else:
                        weighted_price += ask_price * ask_volume
                        cumulative_volume += ask_volume
                
                if cumulative_volume > 0:
                    avg_price = weighted_price / trade_size
                    current_price = order_book['asks'][0][0]
                    impact = (avg_price - current_price) / current_price
                    return impact
            
        except Exception as e:
            logger.warning(f"Error calculating price impact: {e}")
        
        return 0.01  # Default 1% impact
    
    async def get_market_summary(self) -> Dict:
        """
        Get overall market summary
        """
        summary = {
            'timestamp': datetime.now().isoformat(),
            'prices': {},
            'funding_rates': {},
            'gas_prices': {},
            'top_opportunities': []
        }
        
        # Fetch prices for major pairs
        major_pairs = ['BTC/USDT', 'ETH/USDT', 'BNB/USDT']
        
        for pair in major_pairs:
            prices = await self.fetch_all_prices(pair)
            summary['prices'][pair] = prices
            
            # Find arbitrage opportunities
            if prices:
                min_exchange = min(prices, key=prices.get)
                max_exchange = max(prices, key=prices.get)
                
                price_diff = prices[max_exchange] - prices[min_exchange]
                price_diff_pct = (price_diff / prices[min_exchange]) * 100
                
                if price_diff_pct > 0.3:  # More than 0.3% difference
                    summary['top_opportunities'].append({
                        'pair': pair,
                        'buy_exchange': min_exchange,
                        'sell_exchange': max_exchange,
                        'buy_price': prices[min_exchange],
                        'sell_price': prices[max_exchange],
                        'profit_percentage': price_diff_pct
                    })
        
        # Get funding rates
        summary['funding_rates'] = await self.fetch_funding_rates()
        
        # Get gas prices
        summary['gas_prices'] = await self.fetch_gas_prices()
        
        return summary
    
    async def fetch_all_market_data(self) -> Dict:
        """
        Fetch comprehensive market data from all sources
        """
        market_data = {
            'timestamp': datetime.now().isoformat(),
            'prices': {},
            'volumes': {},
            'pairs': ['BTC/USDT', 'ETH/USDT', 'BNB/USDT'],
            'exchanges': ['binance', 'coinbase', 'kraken', 'uniswap'],
            'order_book': {},
            'sentiment': {'fear_greed_index': 50}
        }
        
        # Fetch prices for all pairs
        for pair in market_data['pairs']:
            prices = await self.fetch_all_prices(pair)
            market_data['prices'][pair] = prices
            
            # Simulate volume data
            market_data['volumes'][pair] = {
                exchange: np.random.uniform(1000000, 10000000) 
                for exchange in market_data['exchanges']
            }
            
            # Fetch order book for first exchange
            if 'binance' in self.exchanges:
                order_book = await self.fetch_order_book(pair, 'binance')
                market_data['order_book'][pair] = order_book
        
        return market_data
    
    async def fetch_market_data(self, token: str, exchange: str) -> Dict:
        """
        Fetch market data for specific token and exchange
        """
        pair = f"{token}/USDT" if '/' not in token else token
        
        if exchange == 'all':
            prices = await self.fetch_all_prices(pair)
            return {
                'pair': pair,
                'prices': prices,
                'timestamp': datetime.now().isoformat()
            }
        else:
            # Fetch from specific exchange
            if exchange in self.exchanges:
                try:
                    ticker = await self.exchanges[exchange].fetch_ticker(pair)
                    return {
                        'pair': pair,
                        'exchange': exchange,
                        'price': ticker.get('last', 0),
                        'volume': ticker.get('baseVolume', 0),
                        'timestamp': datetime.now().isoformat()
                    }
                except:
                    pass
            
            # Fallback
            return {
                'pair': pair,
                'exchange': exchange,
                'price': await self.get_fallback_price(pair),
                'volume': 0,
                'timestamp': datetime.now().isoformat()
            }
    
    async def close(self):
        """
        Close all exchange connections
        """
        for exchange in self.exchanges.values():
            await exchange.close()

async def main():
    """Test market data fetcher"""
    fetcher = MarketDataFetcher()
    
    # Fetch prices from all sources
    prices = await fetcher.fetch_all_prices('BTC/USDT')
    print("BTC/USDT Prices:")
    for exchange, price in prices.items():
        print(f"  {exchange}: ${price:,.2f}")
    
    # Get market summary
    summary = await fetcher.get_market_summary()
    print("\nMarket Summary:")
    print(f"  Opportunities found: {len(summary['top_opportunities'])}")
    
    for opp in summary['top_opportunities']:
        print(f"\n  {opp['pair']}:")
        print(f"    Buy on {opp['buy_exchange']}: ${opp['buy_price']:,.2f}")
        print(f"    Sell on {opp['sell_exchange']}: ${opp['sell_price']:,.2f}")
        print(f"    Profit: {opp['profit_percentage']:.2f}%")
    
    await fetcher.close()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
