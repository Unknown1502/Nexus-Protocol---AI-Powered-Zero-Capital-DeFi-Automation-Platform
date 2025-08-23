"""
Download Financial Datasets for Nexus Protocol
Includes cryptocurrency, stock market, sentiment, and economic data
"""

import os
import pandas as pd
import numpy as np
import requests
import zipfile
import json
from pathlib import Path
from typing import Dict, List, Tuple
import yfinance as yf
from datetime import datetime, timedelta
import logging
import time
from tqdm import tqdm

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FinancialDatasetDownloader:
    """Downloads and prepares financial datasets for training"""
    
    def __init__(self, data_dir: str = "backend/data/datasets/financial"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Dataset paths
        self.crypto_dir = self.data_dir / "crypto"
        self.stocks_dir = self.data_dir / "stocks"
        self.sentiment_dir = self.data_dir / "sentiment"
        self.economic_dir = self.data_dir / "economic"
        
        # Create subdirectories
        for dir_path in [self.crypto_dir, self.stocks_dir, self.sentiment_dir, self.economic_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def download_bitcoin_historical(self) -> pd.DataFrame:
        """Download Bitcoin historical data from Yahoo Finance"""
        logger.info("📊 Downloading Bitcoin historical data...")
        
        try:
            # Download BTC-USD data from 2014 to present
            btc = yf.Ticker("BTC-USD")
            df = btc.history(start="2014-01-01", end=datetime.now().strftime("%Y-%m-%d"))
            
            # Add technical indicators
            df['Returns'] = df['Close'].pct_change()
            df['Volatility'] = df['Returns'].rolling(window=20).std()
            df['MA_7'] = df['Close'].rolling(window=7).mean()
            df['MA_30'] = df['Close'].rolling(window=30).mean()
            df['RSI'] = self._calculate_rsi(df['Close'])
            df['Volume_MA'] = df['Volume'].rolling(window=10).mean()
            
            # Save to CSV
            output_path = self.crypto_dir / "bitcoin_historical.csv"
            df.to_csv(output_path)
            logger.info(f"✅ Saved Bitcoin data: {len(df)} records to {output_path}")
            
            return df
            
        except Exception as e:
            logger.error(f"❌ Error downloading Bitcoin data: {e}")
            return pd.DataFrame()
    
    def download_ethereum_historical(self) -> pd.DataFrame:
        """Download Ethereum historical data"""
        logger.info("📊 Downloading Ethereum historical data...")
        
        try:
            eth = yf.Ticker("ETH-USD")
            df = eth.history(start="2016-01-01", end=datetime.now().strftime("%Y-%m-%d"))
            
            # Add indicators
            df['Returns'] = df['Close'].pct_change()
            df['Volatility'] = df['Returns'].rolling(window=20).std()
            df['RSI'] = self._calculate_rsi(df['Close'])
            
            output_path = self.crypto_dir / "ethereum_historical.csv"
            df.to_csv(output_path)
            logger.info(f"✅ Saved Ethereum data: {len(df)} records")
            
            return df
            
        except Exception as e:
            logger.error(f"❌ Error downloading Ethereum data: {e}")
            return pd.DataFrame()
    
    def download_sp500_stocks(self, num_stocks: int = 50) -> Dict[str, pd.DataFrame]:
        """Download S&P 500 stock data"""
        logger.info(f"📊 Downloading top {num_stocks} S&P 500 stocks...")
        
        # Top S&P 500 stocks by market cap
        top_stocks = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'META', 'TSLA', 'BRK-B', 
                     'JPM', 'JNJ', 'V', 'UNH', 'PG', 'MA', 'HD', 'DIS', 'BAC', 'XOM',
                     'PFE', 'ABBV', 'KO', 'AVGO', 'NKE', 'TMO', 'CSCO', 'PEP', 'CVX',
                     'WMT', 'ABT', 'MRK', 'VZ', 'ADBE', 'CRM', 'CMCSA', 'NFLX', 'INTC',
                     'WFC', 'T', 'AMD', 'UPS', 'PM', 'RTX', 'NEE', 'BMY', 'QCOM', 'HON',
                     'COST', 'ORCL', 'TXN', 'UNP'][:num_stocks]
        
        stock_data = {}
        
        for symbol in tqdm(top_stocks, desc="Downloading stocks"):
            try:
                stock = yf.Ticker(symbol)
                df = stock.history(start="2019-01-01", end=datetime.now().strftime("%Y-%m-%d"))
                
                if not df.empty:
                    # Add indicators
                    df['Returns'] = df['Close'].pct_change()
                    df['Volatility'] = df['Returns'].rolling(window=20).std()
                    df['RSI'] = self._calculate_rsi(df['Close'])
                    df['MACD'] = self._calculate_macd(df['Close'])
                    
                    stock_data[symbol] = df
                    
                    # Save individual stock
                    output_path = self.stocks_dir / f"{symbol}.csv"
                    df.to_csv(output_path)
                
                time.sleep(0.1)  # Rate limiting
                
            except Exception as e:
                logger.warning(f"Failed to download {symbol}: {e}")
                continue
        
        logger.info(f"✅ Downloaded {len(stock_data)} stocks")
        return stock_data
    
    def download_vix_data(self) -> pd.DataFrame:
        """Download VIX (Volatility Index) data"""
        logger.info("📊 Downloading VIX volatility index...")
        
        try:
            vix = yf.Ticker("^VIX")
            df = vix.history(start="2010-01-01", end=datetime.now().strftime("%Y-%m-%d"))
            
            # Classify volatility regimes
            df['Volatility_Regime'] = pd.cut(df['Close'], 
                                            bins=[0, 15, 25, 40, 100],
                                            labels=['Low', 'Normal', 'High', 'Extreme'])
            
            output_path = self.economic_dir / "vix_historical.csv"
            df.to_csv(output_path)
            logger.info(f"✅ Saved VIX data: {len(df)} records")
            
            return df
            
        except Exception as e:
            logger.error(f"❌ Error downloading VIX data: {e}")
            return pd.DataFrame()
    
    def create_sentiment_dataset(self) -> pd.DataFrame:
        """Create synthetic financial sentiment dataset with realistic patterns"""
        logger.info("📊 Creating financial sentiment dataset...")
        
        # Financial sentiment phrases with labels
        sentiment_data = [
            # Positive sentiments
            ("Company reports record-breaking quarterly earnings", "positive", 0.9),
            ("Stock surges on strong revenue growth", "positive", 0.85),
            ("Analysts upgrade rating to strong buy", "positive", 0.8),
            ("New product launch exceeds expectations", "positive", 0.75),
            ("Market rallies on positive economic data", "positive", 0.7),
            ("Company announces dividend increase", "positive", 0.65),
            ("Merger approved by regulators", "positive", 0.7),
            ("CEO expresses confidence in future growth", "positive", 0.6),
            
            # Negative sentiments
            ("Company misses earnings expectations", "negative", 0.85),
            ("Stock plummets on weak guidance", "negative", 0.9),
            ("Analysts downgrade to sell rating", "negative", 0.8),
            ("Regulatory investigation announced", "negative", 0.75),
            ("Market crashes on recession fears", "negative", 0.95),
            ("Company announces layoffs", "negative", 0.7),
            ("Product recall impacts revenue", "negative", 0.65),
            ("Bankruptcy filing expected", "negative", 0.95),
            
            # Neutral sentiments
            ("Company maintains guidance", "neutral", 0.5),
            ("Trading volume remains steady", "neutral", 0.5),
            ("Market awaits Fed decision", "neutral", 0.45),
            ("Earnings in line with expectations", "neutral", 0.5),
            ("Stock trades sideways", "neutral", 0.5),
            ("No significant news reported", "neutral", 0.5),
        ]
        
        # Expand dataset with variations
        expanded_data = []
        for text, sentiment, confidence in sentiment_data * 100:  # Create 2000+ samples
            # Add some variation
            noise = np.random.normal(0, 0.05)
            confidence_adj = max(0, min(1, confidence + noise))
            
            expanded_data.append({
                'text': text,
                'sentiment': sentiment,
                'confidence': confidence_adj,
                'timestamp': datetime.now() - timedelta(days=np.random.randint(0, 365))
            })
        
        df = pd.DataFrame(expanded_data)
        
        # Save sentiment dataset
        output_path = self.sentiment_dir / "financial_sentiment.csv"
        df.to_csv(output_path, index=False)
        logger.info(f"✅ Created sentiment dataset: {len(df)} samples")
        
        return df
    
    def download_crypto_fear_greed(self) -> pd.DataFrame:
        """Download Crypto Fear & Greed Index data"""
        logger.info("📊 Downloading Crypto Fear & Greed Index...")
        
        try:
            # API endpoint for Fear & Greed Index
            url = "https://api.alternative.me/fng/?limit=2000"
            response = requests.get(url)
            
            if response.status_code == 200:
                data = response.json()['data']
                
                # Convert to DataFrame
                df = pd.DataFrame(data)
                df['timestamp'] = pd.to_datetime(df['timestamp'].astype(int), unit='s')
                df['value'] = df['value'].astype(float)
                
                # Add classification
                df['classification'] = df['value_classification']
                
                # Save to CSV
                output_path = self.sentiment_dir / "crypto_fear_greed.csv"
                df.to_csv(output_path, index=False)
                logger.info(f"✅ Saved Fear & Greed data: {len(df)} records")
                
                return df
            else:
                logger.error(f"Failed to download Fear & Greed data: {response.status_code}")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"❌ Error downloading Fear & Greed data: {e}")
            return pd.DataFrame()
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def _calculate_macd(self, prices: pd.Series) -> pd.Series:
        """Calculate MACD indicator"""
        exp1 = prices.ewm(span=12, adjust=False).mean()
        exp2 = prices.ewm(span=26, adjust=False).mean()
        macd = exp1 - exp2
        return macd
    
    def prepare_training_data(self) -> Dict[str, np.ndarray]:
        """Prepare all downloaded data for training"""
        logger.info("🔧 Preparing training data...")
        
        training_data = {}
        
        # Load Bitcoin data
        btc_path = self.crypto_dir / "bitcoin_historical.csv"
        if btc_path.exists():
            btc_df = pd.read_csv(btc_path, index_col=0)
            btc_df = btc_df.dropna()
            
            # Prepare features
            features = ['Open', 'High', 'Low', 'Close', 'Volume', 'Returns', 
                       'Volatility', 'RSI', 'MA_7', 'MA_30']
            
            available_features = [f for f in features if f in btc_df.columns]
            if available_features:
                X_btc = btc_df[available_features].values
                training_data['bitcoin'] = X_btc
                logger.info(f"✅ Prepared Bitcoin data: {X_btc.shape}")
        
        # Load Ethereum data
        eth_path = self.crypto_dir / "ethereum_historical.csv"
        if eth_path.exists():
            eth_df = pd.read_csv(eth_path, index_col=0)
            eth_df = eth_df.dropna()
            
            features = ['Open', 'High', 'Low', 'Close', 'Volume', 'Returns', 'Volatility', 'RSI']
            available_features = [f for f in features if f in eth_df.columns]
            
            if available_features:
                X_eth = eth_df[available_features].values
                training_data['ethereum'] = X_eth
                logger.info(f"✅ Prepared Ethereum data: {X_eth.shape}")
        
        # Load VIX data
        vix_path = self.economic_dir / "vix_historical.csv"
        if vix_path.exists():
            vix_df = pd.read_csv(vix_path, index_col=0)
            vix_df = vix_df.dropna()
            
            if 'Close' in vix_df.columns:
                X_vix = vix_df[['Open', 'High', 'Low', 'Close', 'Volume']].values
                training_data['vix'] = X_vix
                logger.info(f"✅ Prepared VIX data: {X_vix.shape}")
        
        # Load sentiment data
        sentiment_path = self.sentiment_dir / "financial_sentiment.csv"
        if sentiment_path.exists():
            sentiment_df = pd.read_csv(sentiment_path)
            training_data['sentiment'] = sentiment_df
            logger.info(f"✅ Prepared sentiment data: {len(sentiment_df)} samples")
        
        return training_data
    
    def download_all_datasets(self) -> Dict[str, any]:
        """Download all financial datasets"""
        logger.info("=" * 60)
        logger.info("🚀 DOWNLOADING FINANCIAL DATASETS FOR NEXUS PROTOCOL")
        logger.info("=" * 60)
        
        results = {}
        
        # Download cryptocurrency data
        logger.info("\n📈 Cryptocurrency Datasets:")
        results['bitcoin'] = self.download_bitcoin_historical()
        results['ethereum'] = self.download_ethereum_historical()
        
        # Download stock market data
        logger.info("\n📊 Stock Market Datasets:")
        results['stocks'] = self.download_sp500_stocks(num_stocks=20)
        
        # Download economic indicators
        logger.info("\n📉 Economic Indicators:")
        results['vix'] = self.download_vix_data()
        
        # Download sentiment data
        logger.info("\n💭 Sentiment Datasets:")
        results['sentiment'] = self.create_sentiment_dataset()
        results['fear_greed'] = self.download_crypto_fear_greed()
        
        # Prepare training data
        training_data = self.prepare_training_data()
        
        # Save summary
        summary = {
            'download_timestamp': datetime.now().isoformat(),
            'datasets': {
                'bitcoin': len(results.get('bitcoin', [])),
                'ethereum': len(results.get('ethereum', [])),
                'stocks': len(results.get('stocks', {})),
                'vix': len(results.get('vix', [])),
                'sentiment': len(results.get('sentiment', [])),
                'fear_greed': len(results.get('fear_greed', []))
            },
            'total_samples': sum([len(v) if isinstance(v, (pd.DataFrame, list)) else 0 
                                for v in results.values()])
        }
        
        summary_path = self.data_dir / "download_summary.json"
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        logger.info("\n" + "=" * 60)
        logger.info("✅ DATASET DOWNLOAD COMPLETE!")
        logger.info("=" * 60)
        logger.info(f"📁 Data saved to: {self.data_dir}")
        logger.info(f"📊 Total datasets: {len(results)}")
        logger.info(f"📈 Total samples: {summary['total_samples']:,}")
        
        return results

def main():
    """Main download script"""
    downloader = FinancialDatasetDownloader()
    results = downloader.download_all_datasets()
    return results

if __name__ == "__main__":
    main()
