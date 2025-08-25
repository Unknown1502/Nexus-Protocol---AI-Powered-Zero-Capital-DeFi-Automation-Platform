"""
Real Market Scanner for Live Arbitrage Opportunities
Connects to real cryptocurrency exchanges to find actual arbitrage opportunities
"""

import asyncio
import aiohttp
import ccxt.async_support as ccxt
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging
import json
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RealMarketScanner:
    def __init__(self):
        """Initialize with real exchange connections"""
        # Initialize exchanges (no API keys needed for public data)
        self.exchanges = {
            'binance': ccxt.binance({
                'enableRateLimit': True,
                'options': {'defaultType': 'spot'}
            }),
            'coinbase': ccxt.coinbase({
                'enableRateLimit': True
            }),
            'kraken': ccxt.kraken({
                'enableRateLimit': True
            }),
            'kucoin': ccxt.kucoin({
                'enableRateLimit': True
            }),
            'huobi': ccxt.huobi({
                'enableRateLimit': True
            }),
            'okx': ccxt.okx({
                'enableRateLimit': True
            })
        }
        
        # Common trading pairs to monitor
        self.trading_pairs = [
            'BTC/USDT', 'ETH/USDT', 'BNB/USDT', 'XRP/USDT',
            'ADA/USDT', 'SOL/USDT', 'DOT/USDT', 'MATIC/USDT',
            'LINK/USDT', 'UNI/USDT', 'AVAX/USDT', 'ATOM/USDT'
        ]
        
        # Store latest prices
        self.price_data = {}
        self.order_books = {}
        self.opportunities = []
        
    async def fetch_ticker(self, exchange_name: str, exchange: ccxt.Exchange, symbol: str) -> Optional[Dict]:
        """Fetch ticker data for a symbol from an exchange"""
        try:
            # Check if exchange supports the symbol
            if not exchange.has['fetchTicker']:
                return None
                
            markets = await exchange.load_markets()
            if symbol not in markets:
                return None
                
            ticker = await exchange.fetch_ticker(symbol)
            
            return {
                'exchange': exchange_name,
                'symbol': symbol,
                'bid': ticker['bid'],
                'ask': ticker['ask'],
                'last': ticker['last'],
                'volume': ticker['baseVolume'],
                'timestamp': ticker['timestamp']
            }
        except Exception as e:
            logger.debug(f"Error fetching {symbol} from {exchange_name}: {e}")
            return None
    
    async def fetch_order_book(self, exchange_name: str, exchange: ccxt.Exchange, symbol: str) -> Optional[Dict]:
        """Fetch order book data for deeper liquidity analysis"""
        try:
            if not exchange.has['fetchOrderBook']:
                return None
                
            order_book = await exchange.fetch_order_book(symbol, limit=10)
            
            # Calculate weighted average prices
            bid_volume = sum([bid[1] for bid in order_book['bids'][:5]]) if order_book['bids'] else 0
            ask_volume = sum([ask[1] for ask in order_book['asks'][:5]]) if order_book['asks'] else 0
            
            weighted_bid = sum([bid[0] * bid[1] for bid in order_book['bids'][:5]]) / bid_volume if bid_volume > 0 else 0
            weighted_ask = sum([ask[0] * ask[1] for ask in order_book['asks'][:5]]) / ask_volume if ask_volume > 0 else 0
            
            return {
                'exchange': exchange_name,
                'symbol': symbol,
                'best_bid': order_book['bids'][0][0] if order_book['bids'] else 0,
                'best_ask': order_book['asks'][0][0] if order_book['asks'] else 0,
                'bid_volume': bid_volume,
                'ask_volume': ask_volume,
                'weighted_bid': weighted_bid,
                'weighted_ask': weighted_ask,
                'spread': order_book['asks'][0][0] - order_book['bids'][0][0] if order_book['bids'] and order_book['asks'] else 0,
                'timestamp': order_book['timestamp']
            }
        except Exception as e:
            logger.debug(f"Error fetching order book for {symbol} from {exchange_name}: {e}")
            return None
    
    async def scan_all_exchanges(self):
        """Scan all exchanges for current prices"""
        tasks = []
        
        for exchange_name, exchange in self.exchanges.items():
            for symbol in self.trading_pairs:
                tasks.append(self.fetch_ticker(exchange_name, exchange, symbol))
                
        results = await asyncio.gather(*tasks)
        
        # Organize results by symbol
        for result in results:
            if result:
                symbol = result['symbol']
                if symbol not in self.price_data:
                    self.price_data[symbol] = {}
                self.price_data[symbol][result['exchange']] = result
                
        logger.info(f"Scanned {len(self.exchanges)} exchanges for {len(self.trading_pairs)} pairs")
        
    async def find_arbitrage_opportunities(self) -> List[Dict[str, Any]]:
        """Find real arbitrage opportunities from price data"""
        opportunities = []
        
        for symbol, exchange_data in self.price_data.items():
            if len(exchange_data) < 2:
                continue
                
            # Find best bid and ask across all exchanges
            best_bid = {'exchange': None, 'price': 0}
            best_ask = {'exchange': None, 'price': float('inf')}
            
            for exchange_name, data in exchange_data.items():
                if data['bid'] and data['bid'] > best_bid['price']:
                    best_bid = {'exchange': exchange_name, 'price': data['bid'], 'volume': data.get('volume', 0)}
                    
                if data['ask'] and data['ask'] < best_ask['price']:
                    best_ask = {'exchange': exchange_name, 'price': data['ask'], 'volume': data.get('volume', 0)}
            
            # Check if there's an arbitrage opportunity
            if best_bid['exchange'] and best_ask['exchange'] and best_bid['exchange'] != best_ask['exchange']:
                spread = best_bid['price'] - best_ask['price']
                spread_pct = (spread / best_ask['price']) * 100
                
                # Consider trading fees (typically 0.1% per trade)
                trading_fee = 0.002  # 0.1% * 2 (buy and sell)
                net_spread_pct = spread_pct - (trading_fee * 100)
                
                if net_spread_pct > 0.1:  # Only consider opportunities > 0.1% profit
                    # Calculate potential profit
                    position_size = min(10000, best_bid['volume'] * best_ask['price'] * 0.1)  # Max $10k or 10% of volume
                    gross_profit = position_size * (spread_pct / 100)
                    fees = position_size * trading_fee
                    net_profit = gross_profit - fees
                    
                    opportunity = {
                        'id': f"{symbol}_{best_ask['exchange']}_{best_bid['exchange']}_{int(datetime.now().timestamp())}",
                        'symbol': symbol,
                        'buy_exchange': best_ask['exchange'],
                        'sell_exchange': best_bid['exchange'],
                        'buy_price': best_ask['price'],
                        'sell_price': best_bid['price'],
                        'spread': spread,
                        'spread_pct': spread_pct,
                        'net_spread_pct': net_spread_pct,
                        'position_size': position_size,
                        'gross_profit': gross_profit,
                        'fees': fees,
                        'net_profit': net_profit,
                        'timestamp': datetime.now().isoformat(),
                        'confidence': min(0.95, net_spread_pct / 2),  # Higher spread = higher confidence
                        'risk_score': max(10, 100 - (net_spread_pct * 20)),  # Lower spread = higher risk
                        'status': 'active'
                    }
                    
                    opportunities.append(opportunity)
        
        # Sort by net profit
        opportunities.sort(key=lambda x: x['net_profit'], reverse=True)
        
        self.opportunities = opportunities[:20]  # Keep top 20 opportunities
        
        logger.info(f"Found {len(self.opportunities)} arbitrage opportunities")
        
        return self.opportunities
    
    async def get_market_metrics(self) -> Dict[str, Any]:
        """Calculate overall market metrics"""
        total_opportunities = len(self.opportunities)
        
        if total_opportunities > 0:
            avg_spread = np.mean([opp['spread_pct'] for opp in self.opportunities])
            total_potential_profit = sum([opp['net_profit'] for opp in self.opportunities])
            best_opportunity = self.opportunities[0] if self.opportunities else None
        else:
            avg_spread = 0
            total_potential_profit = 0
            best_opportunity = None
        
        return {
            'total_opportunities': total_opportunities,
            'average_spread_pct': round(avg_spread, 3),
            'total_potential_profit': round(total_potential_profit, 2),
            'best_opportunity': best_opportunity,
            'exchanges_active': len(self.exchanges),
            'pairs_monitored': len(self.trading_pairs),
            'last_scan': datetime.now().isoformat()
        }
    
    async def continuous_scan(self, interval: int = 10):
        """Continuously scan markets for opportunities"""
        logger.info(f"Starting continuous market scan with {interval}s interval")
        
        while True:
            try:
                await self.scan_all_exchanges()
                await self.find_arbitrage_opportunities()
                
                metrics = await self.get_market_metrics()
                
                # Save to file for API to read
                output_file = Path("backend/data/live_opportunities.json")
                output_file.parent.mkdir(exist_ok=True, parents=True)
                
                with open(output_file, 'w') as f:
                    json.dump({
                        'opportunities': self.opportunities,
                        'metrics': metrics,
                        'timestamp': datetime.now().isoformat()
                    }, f, indent=2)
                
                logger.info(f"Updated live opportunities: {metrics['total_opportunities']} found")
                
                await asyncio.sleep(interval)
                
            except Exception as e:
                logger.error(f"Error in continuous scan: {e}")
                await asyncio.sleep(interval)
    
    async def close(self):
        """Close all exchange connections"""
        for exchange in self.exchanges.values():
            await exchange.close()

async def main():
    """Main function to run the scanner"""
    scanner = RealMarketScanner()
    
    try:
        # Run continuous scanning
        await scanner.continuous_scan(interval=10)
    finally:
        await scanner.close()

if __name__ == "__main__":
    print("="*60)
    print("REAL-TIME ARBITRAGE SCANNER")
    print("="*60)
    print("Scanning real cryptocurrency exchanges for arbitrage opportunities...")
    print("Press Ctrl+C to stop")
    print("-"*60)
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nScanner stopped by user")
