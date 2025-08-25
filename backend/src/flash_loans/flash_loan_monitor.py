"""
Flash Loan Opportunity Monitor
Continuously scans for profitable arbitrage opportunities across DEXs
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from decimal import Decimal
import json
import time
import aiohttp
from web3 import Web3

logger = logging.getLogger(__name__)

@dataclass
class PriceData:
    """Price data from a DEX"""
    dex: str
    token_pair: str
    price: float
    liquidity: float
    timestamp: datetime
    block_number: int

@dataclass
class ArbitrageOpportunity:
    """Identified arbitrage opportunity"""
    id: str
    token_a: str
    token_b: str
    dex_buy: str
    dex_sell: str
    price_buy: float
    price_sell: float
    price_diff_pct: float
    estimated_profit_usd: float
    liquidity_available: float
    confidence_score: float
    flash_provider: str
    timestamp: datetime
    expires_at: datetime
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'token_a': self.token_a,
            'token_b': self.token_b,
            'dex_buy': self.dex_buy,
            'dex_sell': self.dex_sell,
            'price_buy': self.price_buy,
            'price_sell': self.price_sell,
            'price_diff_pct': self.price_diff_pct,
            'estimated_profit_usd': self.estimated_profit_usd,
            'liquidity_available': self.liquidity_available,
            'confidence_score': self.confidence_score,
            'flash_provider': self.flash_provider,
            'timestamp': self.timestamp.isoformat(),
            'expires_at': self.expires_at.isoformat()
        }

class FlashLoanMonitor:
    """
    Monitors DEXs for flash loan arbitrage opportunities
    """
    
    def __init__(self, web3_provider: Optional[str] = None):
        # Web3 setup
        self.w3 = Web3(Web3.HTTPProvider(web3_provider or "https://eth-mainnet.g.alchemy.com/v2/demo"))
        
        # DEX configurations
        self.dexs = {
            'uniswap_v2': {
                'factory': '0x5C69bEe701ef814a2B6a3EDD4B1652CB9cc5aA6f',
                'router': '0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D',
                'fee': 0.003
            },
            'uniswap_v3': {
                'factory': '0x1F98431c8aD98523631AE4a59f267346ea31F984',
                'router': '0xE592427A0AEce92De3Edee1F18E0157C05861564',
                'fee': 0.003
            },
            'sushiswap': {
                'factory': '0xC0AEe478e3658e2610c5F7A4A2E1777cE9e4f2Ac',
                'router': '0xd9e1cE17f2641f24aE83637ab66a2cca9C378B9F',
                'fee': 0.003
            },
            'curve': {
                'registry': '0x90E00ACe148ca3b23Ac1bC8C240C2a7Dd9c2d7f5',
                'fee': 0.0004
            },
            'balancer': {
                'vault': '0xBA12222222228d8Ba445958a75a0704d566BF2C8',
                'fee': 0.001
            }
        }
        
        # Token pairs to monitor
        self.monitored_pairs = [
            ('WETH', 'USDC'),
            ('WETH', 'USDT'),
            ('WETH', 'DAI'),
            ('WBTC', 'WETH'),
            ('USDC', 'USDT'),
            ('USDC', 'DAI'),
            ('WETH', 'WBTC'),
            ('LINK', 'WETH'),
            ('UNI', 'WETH'),
            ('AAVE', 'WETH')
        ]
        
        # Token addresses
        self.tokens = {
            'WETH': '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2',
            'USDC': '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
            'USDT': '0xdAC17F958D2ee523a2206206994597C13D831ec7',
            'DAI': '0x6B175474E89094C44Da98b954EedeAC495271d0F',
            'WBTC': '0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599',
            'LINK': '0x514910771AF9Ca656af840dff83E8264EcF986CA',
            'UNI': '0x1f9840a85d5aF5bf1D1762F925BDADdC4201F984',
            'AAVE': '0x7Fc66500c84A76Ad7e9c93437bFc5Ac33E2DDaE9'
        }
        
        # Monitoring state
        self.price_cache = {}
        self.opportunities = []
        self.monitoring_active = False
        
        # Configuration
        self.min_profit_threshold = 50  # $50 minimum profit
        self.min_price_diff_pct = 0.003  # 0.3% minimum price difference
        self.opportunity_ttl = 30  # seconds
        self.scan_interval = 1  # seconds
        
        # Price feeds
        self.price_feeds = {
            'coingecko': 'https://api.coingecko.com/api/v3',
            '1inch': 'https://api.1inch.io/v5.0/1',
            'dexscreener': 'https://api.dexscreener.com/latest/dex'
        }
        
        # Statistics
        self.stats = {
            'opportunities_found': 0,
            'total_potential_profit': 0,
            'scans_performed': 0,
            'last_opportunity': None
        }
    
    async def start_monitoring(self):
        """Start monitoring for opportunities"""
        logger.info("🔍 Starting Flash Loan Opportunity Monitor...")
        
        self.monitoring_active = True
        
        # Start monitoring tasks
        tasks = [
            asyncio.create_task(self._monitor_price_feeds()),
            asyncio.create_task(self._scan_for_opportunities()),
            asyncio.create_task(self._cleanup_expired_opportunities()),
            asyncio.create_task(self._update_statistics())
        ]
        
        logger.info("✅ Monitor started - scanning for opportunities...")
        
        # Wait for tasks
        await asyncio.gather(*tasks)
    
    async def stop_monitoring(self):
        """Stop monitoring"""
        logger.info("Stopping monitor...")
        self.monitoring_active = False
    
    async def _monitor_price_feeds(self):
        """Monitor price feeds from multiple sources"""
        while self.monitoring_active:
            try:
                # Get prices from multiple sources
                tasks = [
                    self._fetch_uniswap_prices(),
                    self._fetch_sushiswap_prices(),
                    self._fetch_curve_prices(),
                    self._fetch_1inch_prices()
                ]
                
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Update price cache
                for result in results:
                    if isinstance(result, dict):
                        self._update_price_cache(result)
                
                await asyncio.sleep(self.scan_interval)
                
            except Exception as e:
                logger.error(f"Price monitoring error: {e}")
                await asyncio.sleep(5)
    
    async def _scan_for_opportunities(self):
        """Scan for arbitrage opportunities"""
        while self.monitoring_active:
            try:
                opportunities = []
                
                # Check each token pair
                for token_a, token_b in self.monitored_pairs:
                    pair_opportunities = await self._check_pair_arbitrage(token_a, token_b)
                    opportunities.extend(pair_opportunities)
                
                # Filter and rank opportunities
                valid_opportunities = self._filter_opportunities(opportunities)
                ranked_opportunities = self._rank_opportunities(valid_opportunities)
                
                # Update opportunities list
                self.opportunities = ranked_opportunities[:20]  # Keep top 20
                
                # Log if new opportunities found
                if ranked_opportunities:
                    best = ranked_opportunities[0]
                    logger.info(
                        f"💰 Opportunity found: {best.token_a}/{best.token_b} "
                        f"Buy {best.dex_buy} @ ${best.price_buy:.4f}, "
                        f"Sell {best.dex_sell} @ ${best.price_sell:.4f}, "
                        f"Profit: ${best.estimated_profit_usd:.2f}"
                    )
                
                self.stats['scans_performed'] += 1
                
                await asyncio.sleep(self.scan_interval)
                
            except Exception as e:
                logger.error(f"Opportunity scanning error: {e}")
                await asyncio.sleep(5)
    
    async def _check_pair_arbitrage(
        self,
        token_a: str,
        token_b: str
    ) -> List[ArbitrageOpportunity]:
        """Check for arbitrage opportunities in a token pair"""
        opportunities = []
        
        # Get prices from all DEXs
        pair_key = f"{token_a}/{token_b}"
        prices = self._get_pair_prices(pair_key)
        
        if len(prices) < 2:
            return opportunities
        
        # Check all DEX combinations
        dexs = list(prices.keys())
        for i in range(len(dexs)):
            for j in range(i + 1, len(dexs)):
                dex_a, dex_b = dexs[i], dexs[j]
                price_a = prices[dex_a]['price']
                price_b = prices[dex_b]['price']
                
                # Check both directions
                if price_a < price_b:
                    opp = self._create_opportunity(
                        token_a, token_b,
                        dex_a, dex_b,
                        price_a, price_b,
                        prices[dex_a]['liquidity'],
                        prices[dex_b]['liquidity']
                    )
                    if opp:
                        opportunities.append(opp)
                
                if price_b < price_a:
                    opp = self._create_opportunity(
                        token_a, token_b,
                        dex_b, dex_a,
                        price_b, price_a,
                        prices[dex_b]['liquidity'],
                        prices[dex_a]['liquidity']
                    )
                    if opp:
                        opportunities.append(opp)
        
        return opportunities
    
    def _create_opportunity(
        self,
        token_a: str,
        token_b: str,
        dex_buy: str,
        dex_sell: str,
        price_buy: float,
        price_sell: float,
        liquidity_buy: float,
        liquidity_sell: float
    ) -> Optional[ArbitrageOpportunity]:
        """Create an arbitrage opportunity if profitable"""
        # Calculate price difference
        price_diff = price_sell - price_buy
        price_diff_pct = (price_diff / price_buy) * 100
        
        # Check minimum threshold
        if price_diff_pct < self.min_price_diff_pct * 100:
            return None
        
        # Calculate fees
        fee_buy = self.dexs[dex_buy]['fee']
        fee_sell = self.dexs[dex_sell]['fee']
        flash_fee = 0.0005  # Aave flash loan fee
        
        total_fees = fee_buy + fee_sell + flash_fee
        net_profit_pct = price_diff_pct - (total_fees * 100)
        
        if net_profit_pct <= 0:
            return None
        
        # Calculate optimal trade size
        available_liquidity = min(liquidity_buy, liquidity_sell) * 0.1  # Use 10% of liquidity
        max_trade_size = min(available_liquidity, 1000000)  # Cap at $1M
        
        # Estimate profit
        estimated_profit = max_trade_size * (net_profit_pct / 100)
        
        if estimated_profit < self.min_profit_threshold:
            return None
        
        # Calculate confidence score
        confidence = self._calculate_confidence(
            price_diff_pct,
            available_liquidity,
            liquidity_buy,
            liquidity_sell
        )
        
        # Select best flash loan provider
        flash_provider = self._select_flash_provider(token_a, max_trade_size)
        
        return ArbitrageOpportunity(
            id=f"{token_a}_{token_b}_{dex_buy}_{dex_sell}_{int(time.time())}",
            token_a=token_a,
            token_b=token_b,
            dex_buy=dex_buy,
            dex_sell=dex_sell,
            price_buy=price_buy,
            price_sell=price_sell,
            price_diff_pct=price_diff_pct,
            estimated_profit_usd=estimated_profit,
            liquidity_available=available_liquidity,
            confidence_score=confidence,
            flash_provider=flash_provider,
            timestamp=datetime.now(),
            expires_at=datetime.now() + timedelta(seconds=self.opportunity_ttl)
        )
    
    def _calculate_confidence(
        self,
        price_diff_pct: float,
        available_liquidity: float,
        liquidity_buy: float,
        liquidity_sell: float
    ) -> float:
        """Calculate confidence score for opportunity"""
        # Base confidence from price difference
        if price_diff_pct > 2:
            price_confidence = 0.9
        elif price_diff_pct > 1:
            price_confidence = 0.7
        elif price_diff_pct > 0.5:
            price_confidence = 0.5
        else:
            price_confidence = 0.3
        
        # Liquidity confidence
        min_liquidity = min(liquidity_buy, liquidity_sell)
        if min_liquidity > 5000000:  # $5M+
            liquidity_confidence = 0.9
        elif min_liquidity > 1000000:  # $1M+
            liquidity_confidence = 0.7
        elif min_liquidity > 100000:  # $100k+
            liquidity_confidence = 0.5
        else:
            liquidity_confidence = 0.3
        
        # Combined confidence
        return (price_confidence * 0.6 + liquidity_confidence * 0.4)
    
    def _select_flash_provider(self, token: str, amount: float) -> str:
        """Select best flash loan provider for token and amount"""
        # Check token support and fees
        if token in ['USDC', 'USDT', 'DAI', 'WETH']:
            if amount < 1000000:
                return 'balancer'  # No fee for small amounts
            else:
                return 'aave_v3'  # Better liquidity for large amounts
        else:
            return 'aave_v3'  # Most token support
    
    def _filter_opportunities(
        self,
        opportunities: List[ArbitrageOpportunity]
    ) -> List[ArbitrageOpportunity]:
        """Filter valid opportunities"""
        valid = []
        
        for opp in opportunities:
            # Check expiry
            if opp.expires_at < datetime.now():
                continue
            
            # Check minimum profit
            if opp.estimated_profit_usd < self.min_profit_threshold:
                continue
            
            # Check confidence
            if opp.confidence_score < 0.5:
                continue
            
            valid.append(opp)
        
        return valid
    
    def _rank_opportunities(
        self,
        opportunities: List[ArbitrageOpportunity]
    ) -> List[ArbitrageOpportunity]:
        """Rank opportunities by profitability and confidence"""
        # Score = profit * confidence
        scored = [
            (opp, opp.estimated_profit_usd * opp.confidence_score)
            for opp in opportunities
        ]
        
        # Sort by score
        scored.sort(key=lambda x: x[1], reverse=True)
        
        return [opp for opp, _ in scored]
    
    async def _fetch_uniswap_prices(self) -> Dict:
        """Fetch prices from Uniswap"""
        prices = {}
        
        # This would fetch actual prices from Uniswap
        # Simplified for demonstration
        for token_a, token_b in self.monitored_pairs:
            pair_key = f"{token_a}/{token_b}"
            prices[pair_key] = {
                'uniswap_v2': {
                    'price': 2000 + (hash(pair_key) % 100),  # Mock price
                    'liquidity': 1000000 + (hash(pair_key) % 5000000)
                },
                'uniswap_v3': {
                    'price': 2005 + (hash(pair_key) % 100),  # Mock price
                    'liquidity': 2000000 + (hash(pair_key) % 8000000)
                }
            }
        
        return prices
    
    async def _fetch_sushiswap_prices(self) -> Dict:
        """Fetch prices from SushiSwap"""
        prices = {}
        
        # Mock implementation
        for token_a, token_b in self.monitored_pairs:
            pair_key = f"{token_a}/{token_b}"
            prices[pair_key] = {
                'sushiswap': {
                    'price': 1998 + (hash(pair_key + 'sushi') % 100),
                    'liquidity': 800000 + (hash(pair_key) % 3000000)
                }
            }
        
        return prices
    
    async def _fetch_curve_prices(self) -> Dict:
        """Fetch prices from Curve"""
        prices = {}
        
        # Mock implementation for stablecoin pairs
        stable_pairs = [('USDC', 'USDT'), ('USDC', 'DAI'), ('USDT', 'DAI')]
        for token_a, token_b in stable_pairs:
            pair_key = f"{token_a}/{token_b}"
            prices[pair_key] = {
                'curve': {
                    'price': 1.0 + (hash(pair_key + 'curve') % 10) / 10000,
                    'liquidity': 10000000 + (hash(pair_key) % 50000000)
                }
            }
        
        return prices
    
    async def _fetch_1inch_prices(self) -> Dict:
        """Fetch aggregated prices from 1inch"""
        # This would use 1inch API for price aggregation
        # Simplified for demonstration
        return {}
    
    def _update_price_cache(self, prices: Dict):
        """Update price cache with new data"""
        for pair_key, dex_prices in prices.items():
            if pair_key not in self.price_cache:
                self.price_cache[pair_key] = {}
            
            self.price_cache[pair_key].update(dex_prices)
            
            # Add timestamp
            for dex in dex_prices:
                self.price_cache[pair_key][dex]['timestamp'] = datetime.now()
    
    def _get_pair_prices(self, pair_key: str) -> Dict:
        """Get current prices for a pair from cache"""
        if pair_key not in self.price_cache:
            return {}
        
        # Filter out stale prices (older than 10 seconds)
        current_prices = {}
        cutoff = datetime.now() - timedelta(seconds=10)
        
        for dex, data in self.price_cache[pair_key].items():
            if data.get('timestamp', datetime.min) > cutoff:
                current_prices[dex] = data
        
        return current_prices
    
    async def _cleanup_expired_opportunities(self):
        """Remove expired opportunities"""
        while self.monitoring_active:
            try:
                now = datetime.now()
                self.opportunities = [
                    opp for opp in self.opportunities
                    if opp.expires_at > now
                ]
                
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"Cleanup error: {e}")
                await asyncio.sleep(10)
    
    async def _update_statistics(self):
        """Update monitoring statistics"""
        while self.monitoring_active:
            try:
                if self.opportunities:
                    self.stats['opportunities_found'] = len(self.opportunities)
                    self.stats['total_potential_profit'] = sum(
                        opp.estimated_profit_usd for opp in self.opportunities
                    )
                    self.stats['last_opportunity'] = self.opportunities[0].timestamp
                
                # Log statistics
                if self.stats['scans_performed'] % 60 == 0:  # Every minute
                    logger.info(
                        f"📊 Stats - Scans: {self.stats['scans_performed']}, "
                        f"Opportunities: {self.stats['opportunities_found']}, "
                        f"Potential Profit: ${self.stats['total_potential_profit']:.2f}"
                    )
                
                await asyncio.sleep(10)
                
            except Exception as e:
                logger.error(f"Statistics update error: {e}")
                await asyncio.sleep(30)
    
    def get_opportunities(self) -> List[Dict]:
        """Get current opportunities"""
        return [opp.to_dict() for opp in self.opportunities]
    
    def get_statistics(self) -> Dict:
        """Get monitoring statistics"""
        return self.stats.copy()
