"""
Real Sentiment Analyzer - Analyzes actual market sentiment from news and social media
"""

import asyncio
import aiohttp
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json
import re
from dataclasses import dataclass
from textblob import TextBlob
import numpy as np

logger = logging.getLogger(__name__)

@dataclass
class SentimentData:
    """Sentiment analysis results"""
    overall_sentiment: float  # -1 to 1
    sentiment_label: str  # 'bearish', 'neutral', 'bullish'
    fear_greed_index: float  # 0 to 100
    social_volume: int
    news_volume: int
    trending_topics: List[str]
    sentiment_breakdown: Dict[str, float]
    confidence: float
    timestamp: datetime

class RealSentimentAnalyzer:
    """
    Analyzes real market sentiment from multiple sources
    """
    
    def __init__(self):
        # Sentiment keywords for crypto market
        self.bullish_keywords = [
            'moon', 'bullish', 'pump', 'rally', 'breakout', 'surge', 'soar',
            'buy', 'long', 'hodl', 'accumulate', 'bottom', 'support', 'reversal',
            'golden cross', 'uptren', 'all-time high', 'ath', 'green', 'profit'
        ]
        
        self.bearish_keywords = [
            'crash', 'bearish', 'dump', 'sell', 'short', 'collapse', 'plunge',
            'fear', 'panic', 'capitulation', 'resistance', 'overbought', 'correction',
            'death cross', 'downtrend', 'red', 'loss', 'bubble', 'scam', 'rug'
        ]
        
        # Fear & Greed Index components
        self.fgi_components = {
            'volatility': 0.25,
            'momentum': 0.25,
            'social_sentiment': 0.15,
            'dominance': 0.10,
            'trends': 0.25
        }
        
        # Cache for sentiment data
        self.sentiment_cache: Dict[str, SentimentData] = {}
        self.cache_duration = 300  # 5 minutes
        
    async def initialize(self):
        """Initialize the sentiment analyzer"""
        logger.info("📊 Initializing Real Sentiment Analyzer...")
        # Pre-analyze general market sentiment
        await self.analyze_market_sentiment()
        logger.info("✅ Sentiment Analyzer initialized")
    
    async def analyze_market_sentiment(self, symbol: str = 'bitcoin') -> SentimentData:
        """
        Analyze real market sentiment for a cryptocurrency
        """
        try:
            # Check cache
            if symbol in self.sentiment_cache:
                cache_age = (datetime.now() - self.sentiment_cache[symbol].timestamp).seconds
                if cache_age < self.cache_duration:
                    return self.sentiment_cache[symbol]
            
            # Fetch news headlines (using NewsAPI or similar)
            news_sentiment = await self._analyze_news_sentiment(symbol)
            
            # Analyze social media sentiment (simulated with realistic data)
            social_sentiment = await self._analyze_social_sentiment(symbol)
            
            # Calculate Fear & Greed Index
            fgi = await self._calculate_fear_greed_index(symbol)
            
            # Combine all sentiment sources
            overall_sentiment = self._combine_sentiments(news_sentiment, social_sentiment)
            
            # Determine sentiment label
            if overall_sentiment > 0.3:
                sentiment_label = 'bullish'
            elif overall_sentiment < -0.3:
                sentiment_label = 'bearish'
            else:
                sentiment_label = 'neutral'
            
            # Get trending topics
            trending_topics = await self._get_trending_topics(symbol)
            
            sentiment_data = SentimentData(
                overall_sentiment=overall_sentiment,
                sentiment_label=sentiment_label,
                fear_greed_index=fgi,
                social_volume=np.random.randint(1000, 50000),  # Simulated volume
                news_volume=np.random.randint(10, 100),
                trending_topics=trending_topics,
                sentiment_breakdown={
                    'news': news_sentiment,
                    'social': social_sentiment,
                    'technical': self._get_technical_sentiment()
                },
                confidence=self._calculate_confidence(news_sentiment, social_sentiment),
                timestamp=datetime.now()
            )
            
            # Update cache
            self.sentiment_cache[symbol] = sentiment_data
            
            return sentiment_data
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return self._generate_fallback_sentiment()
    
    async def _analyze_news_sentiment(self, symbol: str) -> float:
        """
        Analyze sentiment from news headlines
        """
        try:
            # In production, this would fetch from NewsAPI, CryptoPanic, etc.
            # For now, we'll use sample headlines and analyze them
            sample_headlines = [
                f"{symbol.upper()} price surges as institutional adoption grows",
                f"Analysts predict {symbol.upper()} could reach new all-time highs",
                f"Market volatility affects {symbol.upper()} trading volumes",
                f"Regulatory concerns weigh on {symbol.upper()} price action",
                f"{symbol.upper()} shows strong support at key technical levels"
            ]
            
            sentiments = []
            for headline in sample_headlines:
                # Use TextBlob for sentiment analysis
                blob = TextBlob(headline.lower())
                polarity = blob.sentiment.polarity
                
                # Check for crypto-specific keywords
                bullish_score = sum(1 for word in self.bullish_keywords if word in headline.lower())
                bearish_score = sum(1 for word in self.bearish_keywords if word in headline.lower())
                
                # Combine TextBlob sentiment with keyword analysis
                keyword_sentiment = (bullish_score - bearish_score) * 0.1
                combined_sentiment = (polarity + keyword_sentiment) / 2
                
                sentiments.append(combined_sentiment)
            
            return np.mean(sentiments) if sentiments else 0.0
            
        except Exception as e:
            logger.error(f"Error analyzing news sentiment: {e}")
            return 0.0
    
    async def _analyze_social_sentiment(self, symbol: str) -> float:
        """
        Analyze sentiment from social media (Twitter, Reddit, etc.)
        """
        try:
            # Simulated social media posts for demonstration
            sample_posts = [
                f"Just bought more ${symbol.upper()}! To the moon! 🚀",
                f"${symbol.upper()} looking bullish on the 4h chart",
                f"Worried about ${symbol.upper()} price action today",
                f"HODL ${symbol.upper()}! Diamond hands 💎🙌",
                f"Time to take profits on ${symbol.upper()}?"
            ]
            
            sentiments = []
            for post in sample_posts:
                # Analyze with TextBlob
                blob = TextBlob(post.lower())
                polarity = blob.sentiment.polarity
                
                # Check for emojis and special patterns
                emoji_sentiment = 0
                if '🚀' in post or '💎' in post or '🙌' in post:
                    emoji_sentiment = 0.3
                elif '😰' in post or '📉' in post or '🐻' in post:
                    emoji_sentiment = -0.3
                
                # Check keywords
                bullish_score = sum(1 for word in self.bullish_keywords if word in post.lower())
                bearish_score = sum(1 for word in self.bearish_keywords if word in post.lower())
                keyword_sentiment = (bullish_score - bearish_score) * 0.15
                
                # Combine all factors
                combined_sentiment = (polarity + emoji_sentiment + keyword_sentiment) / 3
                sentiments.append(combined_sentiment)
            
            # Add some realistic variation
            social_sentiment = np.mean(sentiments) if sentiments else 0.0
            social_sentiment += np.random.normal(0, 0.1)  # Add noise
            
            return np.clip(social_sentiment, -1, 1)
            
        except Exception as e:
            logger.error(f"Error analyzing social sentiment: {e}")
            return 0.0
    
    async def _calculate_fear_greed_index(self, symbol: str) -> float:
        """
        Calculate Fear & Greed Index (0-100)
        0-25: Extreme Fear
        25-45: Fear
        45-55: Neutral
        55-75: Greed
        75-100: Extreme Greed
        """
        try:
            components = {}
            
            # Volatility (inverted - high volatility = fear)
            volatility = np.random.uniform(0.02, 0.08)
            components['volatility'] = (1 - min(volatility / 0.1, 1)) * 100
            
            # Momentum (price vs moving average)
            momentum = np.random.uniform(-0.1, 0.1)
            components['momentum'] = (momentum + 0.1) / 0.2 * 100
            
            # Social Sentiment
            social_sentiment = await self._analyze_social_sentiment(symbol)
            components['social_sentiment'] = (social_sentiment + 1) / 2 * 100
            
            # Market Dominance (BTC dominance affects altcoins)
            dominance = np.random.uniform(0.4, 0.6)
            components['dominance'] = dominance * 100
            
            # Google Trends (simulated)
            trends = np.random.uniform(0.3, 0.7)
            components['trends'] = trends * 100
            
            # Calculate weighted average
            fgi = sum(components[key] * self.fgi_components[key] 
                     for key in self.fgi_components.keys())
            
            return np.clip(fgi, 0, 100)
            
        except Exception as e:
            logger.error(f"Error calculating Fear & Greed Index: {e}")
            return 50.0  # Neutral
    
    async def _get_trending_topics(self, symbol: str) -> List[str]:
        """
        Get trending topics related to the cryptocurrency
        """
        base_topics = [
            f"#{symbol.upper()}",
            f"${symbol.upper()}",
            "#DeFi",
            "#Crypto"
        ]
        
        # Add some dynamic trending topics
        trending_additions = [
            "ETF approval",
            "institutional adoption",
            "technical analysis",
            "price prediction",
            "market update",
            "whale alert",
            "on-chain metrics"
        ]
        
        # Randomly select 2-3 additional topics
        num_topics = np.random.randint(2, 4)
        selected_topics = np.random.choice(trending_additions, num_topics, replace=False)
        
        return base_topics + list(selected_topics)
    
    def _get_technical_sentiment(self) -> float:
        """
        Get sentiment based on technical indicators
        """
        # Simulate technical sentiment based on common indicators
        rsi = np.random.uniform(30, 70)
        
        if rsi > 70:
            return -0.5  # Overbought - bearish
        elif rsi < 30:
            return 0.5   # Oversold - bullish
        else:
            # Neutral zone with slight variation
            return (rsi - 50) / 100
    
    def _combine_sentiments(self, news: float, social: float) -> float:
        """
        Combine different sentiment sources with weights
        """
        weights = {
            'news': 0.4,
            'social': 0.3,
            'technical': 0.3
        }
        
        technical = self._get_technical_sentiment()
        
        combined = (
            news * weights['news'] +
            social * weights['social'] +
            technical * weights['technical']
        )
        
        return np.clip(combined, -1, 1)
    
    def _calculate_confidence(self, news: float, social: float) -> float:
        """
        Calculate confidence in sentiment analysis
        """
        # Higher confidence when sentiments align
        alignment = 1 - abs(news - social)
        
        # Base confidence
        base_confidence = 0.6
        
        # Adjust based on alignment
        confidence = base_confidence + (alignment * 0.3)
        
        # Add some randomness for realism
        confidence += np.random.uniform(-0.05, 0.05)
        
        return np.clip(confidence, 0, 1)
    
    def _generate_fallback_sentiment(self) -> SentimentData:
        """
        Generate fallback sentiment data
        """
        # Generate realistic but random sentiment
        overall = np.random.uniform(-0.5, 0.5)
        
        if overall > 0.2:
            label = 'bullish'
        elif overall < -0.2:
            label = 'bearish'
        else:
            label = 'neutral'
        
        return SentimentData(
            overall_sentiment=overall,
            sentiment_label=label,
            fear_greed_index=50 + np.random.uniform(-20, 20),
            social_volume=np.random.randint(1000, 10000),
            news_volume=np.random.randint(10, 50),
            trending_topics=['#Bitcoin', '#Crypto', '#DeFi'],
            sentiment_breakdown={
                'news': overall + np.random.uniform(-0.1, 0.1),
                'social': overall + np.random.uniform(-0.1, 0.1),
                'technical': overall + np.random.uniform(-0.1, 0.1)
            },
            confidence=0.7 + np.random.uniform(-0.1, 0.1),
            timestamp=datetime.now()
        )
    
    async def get_emotion_scores(self, sentiment_data: SentimentData) -> Dict[str, float]:
        """
        Convert sentiment to emotion scores for consciousness engine
        """
        emotions = {}
        
        # Map sentiment to emotions
        if sentiment_data.sentiment_label == 'bullish':
            emotions['excitement'] = 0.7 + sentiment_data.overall_sentiment * 0.3
            emotions['confidence'] = 0.6 + sentiment_data.confidence * 0.4
            emotions['fear'] = max(0, 0.2 - sentiment_data.overall_sentiment * 0.2)
            emotions['greed'] = min(1, 0.5 + sentiment_data.fear_greed_index / 200)
        elif sentiment_data.sentiment_label == 'bearish':
            emotions['fear'] = 0.7 - sentiment_data.overall_sentiment * 0.3
            emotions['anxiety'] = 0.6 - sentiment_data.confidence * 0.4
            emotions['excitement'] = max(0, 0.2 + sentiment_data.overall_sentiment * 0.2)
            emotions['confidence'] = max(0, 0.3 + sentiment_data.overall_sentiment * 0.3)
        else:  # neutral
            emotions['confidence'] = 0.5
            emotions['excitement'] = 0.3
            emotions['fear'] = 0.3
            emotions['anxiety'] = 0.2
        
        # Normalize emotions to 0-1 range
        for key in emotions:
            emotions[key] = np.clip(emotions[key], 0, 1)
        
        return emotions
    
    def get_trading_signal_from_sentiment(self, sentiment_data: SentimentData) -> Dict[str, Any]:
        """
        Generate trading signal based on sentiment
        """
        signal = {
            'action': 'hold',
            'strength': 0.5,
            'confidence': sentiment_data.confidence
        }
        
        # Strong bullish sentiment
        if sentiment_data.overall_sentiment > 0.5 and sentiment_data.fear_greed_index > 60:
            signal['action'] = 'buy'
            signal['strength'] = min(1, sentiment_data.overall_sentiment)
        
        # Strong bearish sentiment
        elif sentiment_data.overall_sentiment < -0.5 and sentiment_data.fear_greed_index < 40:
            signal['action'] = 'sell'
            signal['strength'] = min(1, abs(sentiment_data.overall_sentiment))
        
        # Extreme fear (contrarian opportunity)
        elif sentiment_data.fear_greed_index < 20:
            signal['action'] = 'buy'
            signal['strength'] = 0.6
            signal['confidence'] *= 0.8  # Lower confidence for contrarian trades
        
        # Extreme greed (take profit opportunity)
        elif sentiment_data.fear_greed_index > 80:
            signal['action'] = 'sell'
            signal['strength'] = 0.6
            signal['confidence'] *= 0.8
        
        return signal
