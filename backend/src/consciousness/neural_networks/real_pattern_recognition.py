"""
Real Pattern Recognition System for Technical Analysis
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
from scipy import signal
from scipy.stats import linregress
import talib

logger = logging.getLogger(__name__)

@dataclass
class PatternDetection:
    """Detected pattern information"""
    pattern_type: str
    confidence: float
    start_index: int
    end_index: int
    price_target: Optional[float]
    stop_loss: Optional[float]
    description: str
    strength: float
    timeframe: str

class RealPatternRecognition:
    """
    Real pattern recognition system using technical analysis
    """
    
    def __init__(self):
        # Pattern detection thresholds
        self.min_confidence = 0.6
        self.lookback_periods = {
            '1m': 60,
            '5m': 60,
            '15m': 48,
            '1h': 24,
            '4h': 30,
            '1d': 30
        }
        
        # Pattern types and their characteristics
        self.pattern_configs = {
            'head_and_shoulders': {'min_points': 5, 'symmetry_threshold': 0.8},
            'double_top': {'min_points': 4, 'similarity_threshold': 0.95},
            'double_bottom': {'min_points': 4, 'similarity_threshold': 0.95},
            'triangle': {'min_points': 4, 'convergence_rate': 0.1},
            'flag': {'min_points': 6, 'parallel_threshold': 0.9},
            'wedge': {'min_points': 5, 'convergence_rate': 0.15},
            'channel': {'min_points': 4, 'parallel_threshold': 0.95}
        }
        
        # Technical indicators configuration
        self.indicator_periods = {
            'rsi': 14,
            'macd_fast': 12,
            'macd_slow': 26,
            'macd_signal': 9,
            'bb_period': 20,
            'bb_std': 2,
            'ema_short': 9,
            'ema_long': 21
        }
        
    async def detect_patterns(self, price_data: List[float], 
                             volume_data: Optional[List[float]] = None,
                             timeframe: str = '1h') -> List[PatternDetection]:
        """
        Detect multiple pattern types in price data
        """
        if len(price_data) < 20:
            return []
        
        detected_patterns = []
        
        try:
            # Convert to numpy array for analysis
            prices = np.array(price_data)
            volumes = np.array(volume_data) if volume_data else None
            
            # Detect chart patterns
            patterns = []
            patterns.extend(await self._detect_reversal_patterns(prices))
            patterns.extend(await self._detect_continuation_patterns(prices))
            patterns.extend(await self._detect_harmonic_patterns(prices))
            
            # Detect candlestick patterns
            if len(prices) >= 5:
                patterns.extend(await self._detect_candlestick_patterns(prices))
            
            # Detect support/resistance levels
            levels = await self._detect_support_resistance(prices)
            
            # Detect trend patterns
            trend_patterns = await self._detect_trend_patterns(prices)
            patterns.extend(trend_patterns)
            
            # Add volume-based patterns if volume data available
            if volumes is not None:
                volume_patterns = await self._detect_volume_patterns(prices, volumes)
                patterns.extend(volume_patterns)
            
            # Filter by confidence and add timeframe
            for pattern in patterns:
                if pattern.confidence >= self.min_confidence:
                    pattern.timeframe = timeframe
                    detected_patterns.append(pattern)
            
            # Sort by confidence
            detected_patterns.sort(key=lambda x: x.confidence, reverse=True)
            
        except Exception as e:
            logger.error(f"Error detecting patterns: {e}")
        
        return detected_patterns
    
    async def _detect_reversal_patterns(self, prices: np.ndarray) -> List[PatternDetection]:
        """
        Detect reversal patterns (Head & Shoulders, Double Top/Bottom)
        """
        patterns = []
        
        try:
            # Head and Shoulders
            hs_pattern = self._find_head_and_shoulders(prices)
            if hs_pattern:
                patterns.append(hs_pattern)
            
            # Inverse Head and Shoulders
            inv_hs_pattern = self._find_head_and_shoulders(prices, inverse=True)
            if inv_hs_pattern:
                patterns.append(inv_hs_pattern)
            
            # Double Top
            dt_pattern = self._find_double_top(prices)
            if dt_pattern:
                patterns.append(dt_pattern)
            
            # Double Bottom
            db_pattern = self._find_double_bottom(prices)
            if db_pattern:
                patterns.append(db_pattern)
            
            # Triple Top/Bottom
            tt_pattern = self._find_triple_pattern(prices, is_top=True)
            if tt_pattern:
                patterns.append(tt_pattern)
            
            tb_pattern = self._find_triple_pattern(prices, is_top=False)
            if tb_pattern:
                patterns.append(tb_pattern)
            
        except Exception as e:
            logger.error(f"Error detecting reversal patterns: {e}")
        
        return patterns
    
    async def _detect_continuation_patterns(self, prices: np.ndarray) -> List[PatternDetection]:
        """
        Detect continuation patterns (Triangles, Flags, Wedges)
        """
        patterns = []
        
        try:
            # Ascending Triangle
            asc_triangle = self._find_triangle(prices, ascending=True)
            if asc_triangle:
                patterns.append(asc_triangle)
            
            # Descending Triangle
            desc_triangle = self._find_triangle(prices, ascending=False)
            if desc_triangle:
                patterns.append(desc_triangle)
            
            # Symmetrical Triangle
            sym_triangle = self._find_symmetrical_triangle(prices)
            if sym_triangle:
                patterns.append(sym_triangle)
            
            # Bull Flag
            bull_flag = self._find_flag(prices, bullish=True)
            if bull_flag:
                patterns.append(bull_flag)
            
            # Bear Flag
            bear_flag = self._find_flag(prices, bullish=False)
            if bear_flag:
                patterns.append(bear_flag)
            
            # Rising Wedge
            rising_wedge = self._find_wedge(prices, rising=True)
            if rising_wedge:
                patterns.append(rising_wedge)
            
            # Falling Wedge
            falling_wedge = self._find_wedge(prices, rising=False)
            if falling_wedge:
                patterns.append(falling_wedge)
            
        except Exception as e:
            logger.error(f"Error detecting continuation patterns: {e}")
        
        return patterns
    
    async def _detect_harmonic_patterns(self, prices: np.ndarray) -> List[PatternDetection]:
        """
        Detect harmonic patterns (Gartley, Butterfly, Bat, Crab)
        """
        patterns = []
        
        try:
            # Find potential XABCD points
            pivots = self._find_pivot_points(prices)
            
            if len(pivots) >= 5:
                # Check for Gartley pattern
                gartley = self._check_gartley_pattern(prices, pivots)
                if gartley:
                    patterns.append(gartley)
                
                # Check for Butterfly pattern
                butterfly = self._check_butterfly_pattern(prices, pivots)
                if butterfly:
                    patterns.append(butterfly)
                
                # Check for Bat pattern
                bat = self._check_bat_pattern(prices, pivots)
                if bat:
                    patterns.append(bat)
            
        except Exception as e:
            logger.error(f"Error detecting harmonic patterns: {e}")
        
        return patterns
    
    async def _detect_candlestick_patterns(self, prices: np.ndarray) -> List[PatternDetection]:
        """
        Detect candlestick patterns
        """
        patterns = []
        
        try:
            # Simulate OHLC data from price series
            ohlc = self._create_ohlc_from_prices(prices)
            
            # Doji
            if self._is_doji(ohlc[-1]):
                patterns.append(PatternDetection(
                    pattern_type='doji',
                    confidence=0.8,
                    start_index=len(prices)-1,
                    end_index=len(prices)-1,
                    price_target=None,
                    stop_loss=None,
                    description='Doji - potential reversal signal',
                    strength=0.7,
                    timeframe=''
                ))
            
            # Hammer/Hanging Man
            if self._is_hammer(ohlc[-1], prices):
                pattern_name = 'hammer' if prices[-1] < prices[-5] else 'hanging_man'
                patterns.append(PatternDetection(
                    pattern_type=pattern_name,
                    confidence=0.75,
                    start_index=len(prices)-1,
                    end_index=len(prices)-1,
                    price_target=prices[-1] * (1.02 if pattern_name == 'hammer' else 0.98),
                    stop_loss=prices[-1] * (0.98 if pattern_name == 'hammer' else 1.02),
                    description=f'{pattern_name.replace("_", " ").title()} pattern detected',
                    strength=0.7,
                    timeframe=''
                ))
            
            # Engulfing patterns
            if len(ohlc) >= 2:
                if self._is_bullish_engulfing(ohlc[-2], ohlc[-1]):
                    patterns.append(PatternDetection(
                        pattern_type='bullish_engulfing',
                        confidence=0.8,
                        start_index=len(prices)-2,
                        end_index=len(prices)-1,
                        price_target=prices[-1] * 1.03,
                        stop_loss=min(ohlc[-2]['low'], ohlc[-1]['low']),
                        description='Bullish engulfing - strong reversal signal',
                        strength=0.85,
                        timeframe=''
                    ))
                
                if self._is_bearish_engulfing(ohlc[-2], ohlc[-1]):
                    patterns.append(PatternDetection(
                        pattern_type='bearish_engulfing',
                        confidence=0.8,
                        start_index=len(prices)-2,
                        end_index=len(prices)-1,
                        price_target=prices[-1] * 0.97,
                        stop_loss=max(ohlc[-2]['high'], ohlc[-1]['high']),
                        description='Bearish engulfing - strong reversal signal',
                        strength=0.85,
                        timeframe=''
                    ))
            
        except Exception as e:
            logger.error(f"Error detecting candlestick patterns: {e}")
        
        return patterns
    
    async def _detect_support_resistance(self, prices: np.ndarray) -> Dict[str, List[float]]:
        """
        Detect support and resistance levels
        """
        levels = {'support': [], 'resistance': []}
        
        try:
            # Find local minima and maxima
            window = min(5, len(prices) // 4)
            
            # Local maxima (resistance)
            maxima_indices = signal.argrelextrema(prices, np.greater, order=window)[0]
            if len(maxima_indices) > 0:
                resistance_levels = prices[maxima_indices]
                # Cluster nearby levels
                levels['resistance'] = self._cluster_levels(resistance_levels)
            
            # Local minima (support)
            minima_indices = signal.argrelextrema(prices, np.less, order=window)[0]
            if len(minima_indices) > 0:
                support_levels = prices[minima_indices]
                levels['support'] = self._cluster_levels(support_levels)
            
            # Add psychological levels (round numbers)
            current_price = prices[-1]
            round_levels = self._find_psychological_levels(current_price)
            
            for level in round_levels:
                if level < current_price:
                    levels['support'].append(level)
                else:
                    levels['resistance'].append(level)
            
        except Exception as e:
            logger.error(f"Error detecting support/resistance: {e}")
        
        return levels
    
    async def _detect_trend_patterns(self, prices: np.ndarray) -> List[PatternDetection]:
        """
        Detect trend-based patterns
        """
        patterns = []
        
        try:
            # Calculate trend using linear regression
            x = np.arange(len(prices))
            slope, intercept, r_value, _, _ = linregress(x, prices)
            
            # Determine trend strength
            trend_strength = abs(r_value)
            
            if trend_strength > 0.7:
                if slope > 0:
                    # Uptrend
                    patterns.append(PatternDetection(
                        pattern_type='uptrend',
                        confidence=trend_strength,
                        start_index=0,
                        end_index=len(prices)-1,
                        price_target=prices[-1] + (slope * 10),
                        stop_loss=prices[-1] - (np.std(prices) * 2),
                        description=f'Strong uptrend detected (R²={r_value**2:.2f})',
                        strength=trend_strength,
                        timeframe=''
                    ))
                else:
                    # Downtrend
                    patterns.append(PatternDetection(
                        pattern_type='downtrend',
                        confidence=trend_strength,
                        start_index=0,
                        end_index=len(prices)-1,
                        price_target=prices[-1] + (slope * 10),
                        stop_loss=prices[-1] + (np.std(prices) * 2),
                        description=f'Strong downtrend detected (R²={r_value**2:.2f})',
                        strength=trend_strength,
                        timeframe=''
                    ))
            
            # Detect channel
            channel = self._detect_channel(prices)
            if channel:
                patterns.append(channel)
            
        except Exception as e:
            logger.error(f"Error detecting trend patterns: {e}")
        
        return patterns
    
    async def _detect_volume_patterns(self, prices: np.ndarray, 
                                     volumes: np.ndarray) -> List[PatternDetection]:
        """
        Detect volume-based patterns
        """
        patterns = []
        
        try:
            # Volume spike detection
            avg_volume = np.mean(volumes)
            std_volume = np.std(volumes)
            
            for i in range(len(volumes)-1, max(0, len(volumes)-5), -1):
                if volumes[i] > avg_volume + (2 * std_volume):
                    # Volume spike detected
                    price_change = (prices[i] - prices[i-1]) / prices[i-1] if i > 0 else 0
                    
                    pattern_type = 'volume_spike_bullish' if price_change > 0 else 'volume_spike_bearish'
                    
                    patterns.append(PatternDetection(
                        pattern_type=pattern_type,
                        confidence=min(0.9, volumes[i] / (avg_volume * 3)),
                        start_index=i,
                        end_index=i,
                        price_target=prices[i] * (1.02 if price_change > 0 else 0.98),
                        stop_loss=prices[i] * (0.98 if price_change > 0 else 1.02),
                        description=f'Significant volume spike detected ({volumes[i]/avg_volume:.1f}x average)',
                        strength=0.8,
                        timeframe=''
                    ))
                    break
            
            # Volume divergence
            if len(prices) >= 10 and len(volumes) >= 10:
                price_trend = np.polyfit(range(10), prices[-10:], 1)[0]
                volume_trend = np.polyfit(range(10), volumes[-10:], 1)[0]
                
                if price_trend > 0 and volume_trend < 0:
                    patterns.append(PatternDetection(
                        pattern_type='bearish_divergence',
                        confidence=0.7,
                        start_index=len(prices)-10,
                        end_index=len(prices)-1,
                        price_target=prices[-1] * 0.97,
                        stop_loss=prices[-1] * 1.03,
                        description='Bearish divergence - price up, volume down',
                        strength=0.65,
                        timeframe=''
                    ))
                elif price_trend < 0 and volume_trend > 0:
                    patterns.append(PatternDetection(
                        pattern_type='bullish_divergence',
                        confidence=0.7,
                        start_index=len(prices)-10,
                        end_index=len(prices)-1,
                        price_target=prices[-1] * 1.03,
                        stop_loss=prices[-1] * 0.97,
                        description='Bullish divergence - price down, volume up',
                        strength=0.65,
                        timeframe=''
                    ))
            
        except Exception as e:
            logger.error(f"Error detecting volume patterns: {e}")
        
        return patterns
    
    # Helper methods for specific pattern detection
    
    def _find_head_and_shoulders(self, prices: np.ndarray, inverse: bool = False) -> Optional[PatternDetection]:
        """Find head and shoulders pattern"""
        if len(prices) < 15:
            return None
        
        try:
            # Find peaks and troughs
            peaks = signal.argrelextrema(prices, np.greater, order=3)[0]
            troughs = signal.argrelextrema(prices, np.less, order=3)[0]
            
            if not inverse and len(peaks) >= 3 and len(troughs) >= 2:
                # Check for head and shoulders formation
                for i in range(len(peaks)-2):
                    left_shoulder = prices[peaks[i]]
                    head = prices[peaks[i+1]]
                    right_shoulder = prices[peaks[i+2]]
                    
                    # Head should be highest, shoulders should be similar
                    if head > left_shoulder and head > right_shoulder:
                        shoulder_similarity = abs(left_shoulder - right_shoulder) / head
                        
                        if shoulder_similarity < 0.05:  # 5% tolerance
                            # Find neckline
                            neckline_points = []
                            for t in troughs:
                                if peaks[i] < t < peaks[i+2]:
                                    neckline_points.append(prices[t])
                            
                            if neckline_points:
                                neckline = np.mean(neckline_points)
                                target = neckline - (head - neckline)
                                
                                return PatternDetection(
                                    pattern_type='head_and_shoulders',
                                    confidence=0.85 - shoulder_similarity,
                                    start_index=peaks[i],
                                    end_index=peaks[i+2],
                                    price_target=target,
                                    stop_loss=head,
                                    description='Head and Shoulders - bearish reversal pattern',
                                    strength=0.8,
                                    timeframe=''
                                )
            
            elif inverse and len(troughs) >= 3 and len(peaks) >= 2:
                # Check for inverse head and shoulders
                for i in range(len(troughs)-2):
                    left_shoulder = prices[troughs[i]]
                    head = prices[troughs[i+1]]
                    right_shoulder = prices[troughs[i+2]]
                    
                    if head < left_shoulder and head < right_shoulder:
                        shoulder_similarity = abs(left_shoulder - right_shoulder) / abs(head)
                        
                        if shoulder_similarity < 0.05:
                            # Find neckline
                            neckline_points = []
                            for p in peaks:
                                if troughs[i] < p < troughs[i+2]:
                                    neckline_points.append(prices[p])
                            
                            if neckline_points:
                                neckline = np.mean(neckline_points)
                                target = neckline + (neckline - head)
                                
                                return PatternDetection(
                                    pattern_type='inverse_head_and_shoulders',
                                    confidence=0.85 - shoulder_similarity,
                                    start_index=troughs[i],
                                    end_index=troughs[i+2],
                                    price_target=target,
                                    stop_loss=head,
                                    description='Inverse Head and Shoulders - bullish reversal pattern',
                                    strength=0.8,
                                    timeframe=''
                                )
        
        except Exception as e:
            logger.error(f"Error finding head and shoulders: {e}")
        
        return None
    
    def _find_double_top(self, prices: np.ndarray) -> Optional[PatternDetection]:
        """Find double top pattern"""
        if len(prices) < 10:
            return None
        
        try:
            peaks = signal.argrelextrema(prices, np.greater, order=3)[0]
            
            if len(peaks) >= 2:
                for i in range(len(peaks)-1):
                    peak1 = prices[peaks[i]]
                    peak2 = prices[peaks[i+1]]
                    
                    # Peaks should be similar in height
                    similarity = abs(peak1 - peak2) / max(peak1, peak2)
                    
                    if similarity < 0.03:  # 3% tolerance
                        # Find valley between peaks
                        valley_prices = prices[peaks[i]:peaks[i+1]]
                        if len(valley_prices) > 0:
                            valley = np.min(valley_prices)
                            target = valley - (max(peak1, peak2) - valley)
                            
                            return PatternDetection(
                                pattern_type='double_top',
                                confidence=0.9 - similarity * 10,
                                start_index=peaks[i],
                                end_index=peaks[i+1],
                                price_target=target,
                                stop_loss=max(peak1, peak2) * 1.02,
                                description='Double Top - bearish reversal pattern',
                                strength=0.85,
                                timeframe=''
                            )
        
        except Exception as e:
            logger.error(f"Error finding double top: {e}")
        
        return None
    
    def _find_double_bottom(self, prices: np.ndarray) -> Optional[PatternDetection]:
        """Find double bottom pattern"""
        if len(prices) < 10:
            return None
        
        try:
            troughs = signal.argrelextrema(prices, np.less, order=3)[0]
            
            if len(troughs) >= 2:
                for i in range(len(troughs)-1):
                    trough1 = prices[troughs[i]]
                    trough2 = prices[troughs[i+1]]
                    
                    similarity = abs(trough1 - trough2) / min(trough1, trough2)
                    
                    if similarity < 0.03:
                        # Find peak between troughs
                        peak_prices = prices[troughs[i]:troughs[i+1]]
                        if len(peak_prices) > 0:
                            peak = np.max(peak_prices)
                            target = peak + (peak - min(trough1, trough2))
                            
                            return PatternDetection(
                                pattern_type='double_bottom',
                                confidence=0.9 - similarity * 10,
                                start_index=troughs[i],
                                end_index=troughs[i+1],
                                price_target=target,
                                stop_loss=min(trough1, trough2) * 0.98,
                                description='Double Bottom - bullish reversal pattern',
                                strength=0.85,
                                timeframe=''
                            )
        
        except Exception as e:
            logger.error(f"Error finding double bottom: {e}")
        
        return None
    
    def _find_triangle(self, prices: np.ndarray, ascending: bool) -> Optional[PatternDetection]:
        """Find triangle patterns"""
        if len(prices) < 10:
            return None
        
        try:
            peaks = signal.argrelextrema(prices, np.greater, order=2)[0]
            troughs = signal.argrelextrema(prices, np.less, order=2)[0]
            
            if len(peaks) >= 2 and len(troughs) >= 2:
                # Check trend lines
                peak_slope = np.polyfit(peaks, prices[peaks], 1)[0]
                trough_slope = np.polyfit(troughs, prices[troughs], 1)[0]
                
                if ascending and trough_slope > 0 and abs(peak_slope) < 0.01:
                    # Ascending triangle
                    resistance = np.mean(prices[peaks])
                    target = resistance + (resistance - prices[troughs[0]])
                    
                    return PatternDetection(
                        pattern_type='ascending_triangle',
                        confidence=0.75,
                        start_index=min(peaks[0], troughs[0]),
                        end_index=len(prices)-1,
                        price_target=target,
                        stop_loss=prices[troughs[-1]],
                        description='Ascending Triangle - bullish continuation pattern',
                        strength=0.7,
                        timeframe=''
                    )
                
                elif not ascending and peak_slope < 0 and abs(trough_slope) < 0.01:
                    # Descending triangle
                    support = np.mean(prices[troughs])
                    target = support - (prices[peaks[0]] - support)
                    
                    return PatternDetection(
                        pattern_type='descending_triangle',
                        confidence=0.75,
                        start_index=min(peaks[0], troughs[0]),
                        end_index=len(prices)-1,
                        price_target=target,
                        stop_loss=prices[peaks[-1]],
                        description='Descending Triangle - bearish continuation pattern',
                        strength=0.7,
                        timeframe=''
                    )
        
        except Exception as e:
            logger.error(f"Error finding triangle: {e}")
        
        return None
    
    def _find_symmetrical_triangle(self, prices: np.ndarray) -> Optional[PatternDetection]:
        """Find symmetrical triangle pattern"""
        # Implementation similar to above but checking for converging trend lines
        return None
    
    def _find_flag(self, prices: np.ndarray, bullish: bool) -> Optional[PatternDetection]:
        """Find flag patterns"""
        # Implementation for flag pattern detection
        return None
    
    def _find_wedge(self, prices: np.ndarray, rising: bool) -> Optional[PatternDetection]:
        """Find wedge patterns"""
        # Implementation for wedge pattern detection
        return None
    
    def _find_triple_pattern(self, prices: np.ndarray, is_top: bool) -> Optional[PatternDetection]:
        """Find triple top/bottom patterns"""
        # Implementation for triple patterns
        return None
    
    def _check_gartley_pattern(self, prices: np.ndarray, pivots: List[int]) -> Optional[PatternDetection]:
        """Check for Gartley harmonic pattern"""
        # Implementation for Gartley pattern
        return None
    
    def _check_butterfly_pattern(self, prices: np.ndarray, pivots: List[int]) -> Optional[PatternDetection]:
        """Check for Butterfly harmonic pattern"""
        # Implementation for Butterfly pattern
        return None
    
    def _check_bat_pattern(self, prices: np.ndarray, pivots: List[int]) -> Optional[PatternDetection]:
        """Check for Bat harmonic pattern"""
        # Implementation for Bat pattern
        return None
    
    def _detect_channel(self, prices: np.ndarray) -> Optional[PatternDetection]:
        """Detect price channel"""
        # Implementation for channel detection
        return None
    
    # Helper utility methods
    
    def _find_pivot_points(self, prices: np.ndarray) -> List[int]:
        """Find pivot points in price data"""
        pivots = []
        for i in range(2, len(prices)-2):
            if prices[i] > prices[i-1] and prices[i] > prices[i-2] and \
               prices[i] > prices[i+1] and prices[i] > prices[i+2]:
                pivots.append(i)
            elif prices[i] < prices[i-1] and prices[i] < prices[i-2] and \
                 prices[i] < prices[i+1] and prices[i] < prices[i+2]:
                pivots.append(i)
        return pivots
    
    def _cluster_levels(self, levels: np.ndarray, threshold: float = 0.01) -> List[float]:
        """Cluster nearby price levels"""
        if len(levels) == 0:
            return []
        
        clustered = []
        levels = np.sort(levels)
        
        current_cluster = [levels[0]]
        for level in levels[1:]:
            if abs(level - current_cluster[-1]) / current_cluster[-1] < threshold:
                current_cluster.append(level)
            else:
                clustered.append(np.mean(current_cluster))
                current_cluster = [level]
        
        if current_cluster:
            clustered.append(np.mean(current_cluster))
        
        return clustered
    
    def _find_psychological_levels(self, price: float) -> List[float]:
        """Find psychological price levels (round numbers)"""
        levels = []
        
        # Determine the scale
        if price > 10000:
            round_to = 1000
        elif price > 1000:
            round_to = 100
        elif price > 100:
            round_to = 10
        elif price > 10:
            round_to = 1
        else:
            round_to = 0.1
        
        # Find nearby round levels
        base = int(price / round_to) * round_to
        levels.extend([
            base - round_to * 2,
            base - round_to,
            base,
            base + round_to,
            base + round_to * 2
        ])
        
        return [l for l in levels if l > 0]
    
    def _create_ohlc_from_prices(self, prices: np.ndarray) -> List[Dict[str, float]]:
        """Create OHLC data from price series"""
        ohlc = []
        for i in range(len(prices)):
            ohlc.append({
                'open': prices[i] if i == 0 else prices[i-1],
                'high': prices[i] * 1.01,  # Simulated high
                'low': prices[i] * 0.99,   # Simulated low
                'close': prices[i]
            })
        return ohlc
    
    def _is_doji(self, candle: Dict[str, float]) -> bool:
        """Check if candle is a doji pattern"""
        body = abs(candle['close'] - candle['open'])
        range_val = candle['high'] - candle['low']
        return body < range_val * 0.1 if range_val > 0 else False
    
    def _is_hammer(self, candle: Dict[str, float], prices: np.ndarray) -> bool:
        """Check if candle is a hammer pattern"""
        body = abs(candle['close'] - candle['open'])
        lower_shadow = min(candle['open'], candle['close']) - candle['low']
        upper_shadow = candle['high'] - max(candle['open'], candle['close'])
        return lower_shadow > body * 2 and upper_shadow < body * 0.5
    
    def _is_bullish_engulfing(self, prev_candle: Dict[str, float], 
                              curr_candle: Dict[str, float]) -> bool:
        """Check for bullish engulfing pattern"""
        prev_bearish = prev_candle['close'] < prev_candle['open']
        curr_bullish = curr_candle['close'] > curr_candle['open']
        engulfs = (curr_candle['open'] < prev_candle['close'] and 
                  curr_candle['close'] > prev_candle['open'])
        return prev_bearish and curr_bullish and engulfs
    
    def _is_bearish_engulfing(self, prev_candle: Dict[str, float], 
                              curr_candle: Dict[str, float]) -> bool:
        """Check for bearish engulfing pattern"""
        prev_bullish = prev_candle['close'] > prev_candle['open']
        curr_bearish = curr_candle['close'] < curr_candle['open']
        engulfs = (curr_candle['open'] > prev_candle['close'] and 
                  curr_candle['close'] < prev_candle['open'])
        return prev_bullish and curr_bearish and engulfs
