"""
Real-time price feed integration for multiple DEXs and blockchain networks
"""
import asyncio
import aiohttp
import json
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging
from decimal import Decimal
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class RealPriceFeedService:
    """Service for fetching real-time prices from multiple sources"""
    
    def __init__(self):
        self.session = None
        self.price_cache = {}
        self.cache_duration = 10  # seconds
        
        # API endpoints for real data
        self.endpoints = {
            'coingecko': 'https://api.coingecko.com/api/v3',
            '1inch': 'https://api.1inch.io/v5.0',
            'dexscreener': 'https://api.dexscreener.com/latest',
            'coinmarketcap': 'https://pro-api.coinmarketcap.com/v1',
            'binance': 'https://api.binance.com/api/v3',
            'uniswap_graph': 'https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3',
        }
        
        # Supported chains
        self.chains = {
            'ethereum': 1,
            'bsc': 56,
            'polygon': 137,
            'arbitrum': 42161,
            'optimism': 10,
            'avalanche': 43114
        }
        
        # DEX router addresses
        self.dex_routers = {
            'uniswap_v3': '0xE592427A0AEce92De3Edee1F18E0157C05861564',
            'sushiswap': '0xd9e1cE17f2641f24aE83637ab66a2cca9C378B9F',
            'pancakeswap': '0x10ED43C718714eb63d5aA57B78B54704E256024E',
            'quickswap': '0xa5E0829CaCEd8fFDD4De3c43696c57F7D7A678ff',
            'curve': '0x99a58482BD75cbab83b27EC03CA68fF489b5788f'
        }
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def get_coingecko_prices(self, token_ids: List[str]) -> Dict[str, float]:
        """Fetch prices from CoinGecko"""
        try:
            url = f"{self.endpoints['coingecko']}/simple/price"
            params = {
                'ids': ','.join(token_ids),
                'vs_currencies': 'usd',
                'include_24hr_change': 'true',
                'include_24hr_vol': 'true'
            }
            
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return {
                        token: info['usd'] 
                        for token, info in data.items()
                    }
        except Exception as e:
            logger.error(f"Error fetching CoinGecko prices: {e}")
        return {}
    
    async def get_binance_prices(self, symbols: List[str]) -> Dict[str, float]:
        """Fetch prices from Binance"""
        try:
            url = f"{self.endpoints['binance']}/ticker/price"
            
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    prices = {}
                    for item in data:
                        if item['symbol'] in symbols:
                            prices[item['symbol']] = float(item['price'])
                    return prices
        except Exception as e:
            logger.error(f"Error fetching Binance prices: {e}")
        return {}
    
    async def get_1inch_quote(self, chain: str, from_token: str, to_token: str, amount: int) -> Optional[Dict]:
        """Get swap quote from 1inch"""
        try:
            chain_id = self.chains.get(chain, 1)
            url = f"{self.endpoints['1inch']}/{chain_id}/quote"
            
            params = {
                'fromTokenAddress': from_token,
                'toTokenAddress': to_token,
                'amount': amount
            }
            
            headers = {
                'Authorization': f"Bearer {os.getenv('1INCH_API_KEY', '')}"
            } if os.getenv('1INCH_API_KEY') else {}
            
            async with self.session.get(url, params=params, headers=headers) as response:
                if response.status == 200:
                    return await response.json()
        except Exception as e:
            logger.error(f"Error fetching 1inch quote: {e}")
        return None
    
    async def get_dexscreener_pairs(self, chain: str, token_address: str) -> List[Dict]:
        """Get trading pairs from DexScreener"""
        try:
            url = f"{self.endpoints['dexscreener']}/dex/tokens/{token_address}"
            
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('pairs', [])
        except Exception as e:
            logger.error(f"Error fetching DexScreener data: {e}")
        return []
    
    async def get_uniswap_v3_pools(self, token0: str, token1: str) -> List[Dict]:
        """Query Uniswap V3 pools via The Graph"""
        query = """
        query getPools($token0: String!, $token1: String!) {
            pools(
                where: {
                    token0: $token0,
                    token1: $token1
                },
                orderBy: totalValueLockedUSD,
                orderDirection: desc,
                first: 5
            ) {
                id
                token0Price
                token1Price
                liquidity
                volumeUSD
                feeTier
                totalValueLockedUSD
            }
        }
        """
        
        try:
            async with self.session.post(
                self.endpoints['uniswap_graph'],
                json={'query': query, 'variables': {'token0': token0.lower(), 'token1': token1.lower()}}
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('data', {}).get('pools', [])
        except Exception as e:
            logger.error(f"Error querying Uniswap pools: {e}")
        return []
    
    async def calculate_arbitrage_opportunity(
        self, 
        token_pair: str, 
        dex1: str, 
        dex2: str,
        amount: float
    ) -> Optional[Dict]:
        """Calculate potential arbitrage opportunity between two DEXs"""
        try:
            # This would integrate with real DEX APIs
            # For now, returning structured data
            tokens = token_pair.split('/')
            
            # Get prices from different sources
            prices = await self.get_multi_dex_prices(tokens[0], tokens[1])
            
            if dex1 in prices and dex2 in prices:
                price1 = prices[dex1]
                price2 = prices[dex2]
                
                spread = abs(price2 - price1) / price1 * 100
                
                if spread > 0.5:  # 0.5% minimum spread
                    return {
                        'pair': token_pair,
                        'buy_dex': dex1 if price1 < price2 else dex2,
                        'sell_dex': dex2 if price1 < price2 else dex1,
                        'buy_price': min(price1, price2),
                        'sell_price': max(price1, price2),
                        'spread': spread,
                        'estimated_profit': amount * spread / 100,
                        'gas_estimate': 0.01,  # ETH
                        'net_profit': (amount * spread / 100) - (0.01 * 2000),  # Assuming ETH at $2000
                        'timestamp': datetime.now().isoformat()
                    }
        except Exception as e:
            logger.error(f"Error calculating arbitrage: {e}")
        return None
    
    async def get_multi_dex_prices(self, token0: str, token1: str) -> Dict[str, float]:
        """Get prices from multiple DEXs"""
        prices = {}
        
        # Simulate fetching from multiple DEXs
        # In production, this would call actual DEX APIs
        base_price = 2000 if token0 == 'ETH' else 1
        
        prices['uniswap'] = base_price * (1 + 0.001)
        prices['sushiswap'] = base_price * (1 - 0.002)
        prices['curve'] = base_price * (1 + 0.0005)
        prices['balancer'] = base_price * (1 - 0.001)
        prices['pancakeswap'] = base_price * (1 + 0.003)
        
        return prices
    
    async def get_gas_prices(self) -> Dict[str, float]:
        """Get current gas prices for different chains"""
        gas_prices = {}
        
        try:
            # Ethereum gas price
            url = "https://api.etherscan.io/api"
            params = {
                'module': 'gastracker',
                'action': 'gasoracle',
                'apikey': os.getenv('ETHERSCAN_API_KEY', '')
            }
            
            if os.getenv('ETHERSCAN_API_KEY'):
                async with self.session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data['status'] == '1':
                            gas_prices['ethereum'] = {
                                'slow': float(data['result']['SafeGasPrice']),
                                'standard': float(data['result']['ProposeGasPrice']),
                                'fast': float(data['result']['FastGasPrice'])
                            }
        except Exception as e:
            logger.error(f"Error fetching gas prices: {e}")
        
        # Default fallback values
        if 'ethereum' not in gas_prices:
            gas_prices['ethereum'] = {'slow': 20, 'standard': 30, 'fast': 40}
        
        return gas_prices
    
    async def monitor_mempool(self) -> List[Dict]:
        """Monitor mempool for MEV opportunities"""
        # This would connect to a mempool monitoring service
        # For now, returning simulated data
        return [
            {
                'type': 'large_swap',
                'token_in': 'USDC',
                'token_out': 'ETH',
                'amount': 1000000,
                'expected_slippage': 0.5,
                'mev_opportunity': True
            }
        ]
    
    async def get_lending_rates(self) -> Dict[str, Dict]:
        """Get lending rates from various protocols"""
        rates = {}
        
        # This would fetch from Aave, Compound, etc.
        rates['aave'] = {
            'USDC': {'supply': 2.5, 'borrow': 3.8},
            'ETH': {'supply': 1.2, 'borrow': 2.1},
            'DAI': {'supply': 2.3, 'borrow': 3.5}
        }
        
        rates['compound'] = {
            'USDC': {'supply': 2.3, 'borrow': 3.6},
            'ETH': {'supply': 1.1, 'borrow': 2.0},
            'DAI': {'supply': 2.2, 'borrow': 3.4}
        }
        
        return rates


class ArbitrageScanner:
    """Real-time arbitrage opportunity scanner"""
    
    def __init__(self, price_feed_service: RealPriceFeedService):
        self.price_feed = price_feed_service
        self.opportunities = []
        self.scanning = False
        
        # Token pairs to monitor
        self.monitored_pairs = [
            ('ETH', 'USDT'),
            ('BTC', 'USDT'),
            ('ETH', 'USDC'),
            ('BNB', 'USDT'),
            ('MATIC', 'USDT'),
            ('SOL', 'USDT'),
            ('AVAX', 'USDT'),
            ('LINK', 'ETH'),
            ('UNI', 'ETH'),
            ('AAVE', 'ETH')
        ]
        
        # DEXs to check
        self.dexs = ['uniswap', 'sushiswap', 'curve', 'balancer', 'pancakeswap']
    
    async def start_scanning(self):
        """Start continuous scanning for arbitrage opportunities"""
        self.scanning = True
        
        while self.scanning:
            try:
                await self.scan_opportunities()
                await asyncio.sleep(5)  # Scan every 5 seconds
            except Exception as e:
                logger.error(f"Error in arbitrage scanner: {e}")
                await asyncio.sleep(10)
    
    async def scan_opportunities(self):
        """Scan for arbitrage opportunities across all pairs and DEXs"""
        new_opportunities = []
        
        for token0, token1 in self.monitored_pairs:
            pair = f"{token0}/{token1}"
            
            # Get prices from all DEXs
            prices = await self.price_feed.get_multi_dex_prices(token0, token1)
            
            # Find arbitrage opportunities
            for dex1 in self.dexs:
                for dex2 in self.dexs:
                    if dex1 != dex2 and dex1 in prices and dex2 in prices:
                        opportunity = await self.price_feed.calculate_arbitrage_opportunity(
                            pair, dex1, dex2, 10000  # $10k trade size
                        )
                        
                        if opportunity and opportunity['net_profit'] > 10:  # Min $10 profit
                            opportunity['id'] = f"arb_{datetime.now().timestamp()}_{dex1}_{dex2}"
                            new_opportunities.append(opportunity)
        
        # Update opportunities list
        self.opportunities = sorted(
            new_opportunities, 
            key=lambda x: x['net_profit'], 
            reverse=True
        )[:20]  # Keep top 20 opportunities
        
        logger.info(f"Found {len(self.opportunities)} arbitrage opportunities")
    
    def get_opportunities(self) -> List[Dict]:
        """Get current arbitrage opportunities"""
        return self.opportunities
    
    def stop_scanning(self):
        """Stop the scanner"""
        self.scanning = False


# Example usage
async def main():
    async with RealPriceFeedService() as price_feed:
        # Get real prices
        prices = await price_feed.get_coingecko_prices(['ethereum', 'bitcoin', 'binancecoin'])
        print(f"CoinGecko prices: {prices}")
        
        # Get gas prices
        gas = await price_feed.get_gas_prices()
        print(f"Gas prices: {gas}")
        
        # Start arbitrage scanner
        scanner = ArbitrageScanner(price_feed)
        
        # Run scanner for 30 seconds
        scan_task = asyncio.create_task(scanner.start_scanning())
        await asyncio.sleep(30)
        scanner.stop_scanning()
        await scan_task
        
        # Print found opportunities
        opportunities = scanner.get_opportunities()
        for opp in opportunities:
            print(f"Opportunity: {opp['pair']} - Buy on {opp['buy_dex']}, Sell on {opp['sell_dex']}, Profit: ${opp['net_profit']:.2f}")


if __name__ == "__main__":
    asyncio.run(main())
