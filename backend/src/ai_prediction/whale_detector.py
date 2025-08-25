"""
Whale Detector for Flash Loan Arbitrage
Detects large traders and market manipulation
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class WhaleTransaction:
    """Data class for whale transaction information"""
    timestamp: datetime
    address: str
    amount: float
    amount_usd: float
    transaction_type: str  # 'buy', 'sell', 'transfer'
    token: str
    whale_type: str
    whale_score: float
    impact_assessment: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp.isoformat(),
            'address': self.address,
            'amount': self.amount,
            'amount_usd': self.amount_usd,
            'transaction_type': self.transaction_type,
            'token': self.token,
            'whale_type': self.whale_type,
            'whale_score': self.whale_score,
            'impact_assessment': self.impact_assessment
        }

class WhaleDetector:
    """
    Detects whale activity and large market movements
    """
    
    def __init__(self):
        self.whale_transactions = []
        self.known_whale_addresses = set()
        self.detection_threshold = 100000  # $100k minimum for whale classification
        self.alerts = []
        self.initialized = False
    
    async def initialize(self):
        """
        Initialize the whale detector
        """
        try:
            logger.info("Initializing Whale Detector...")
            
            # Load known whale addresses (in production, from database)
            self.known_whale_addresses = set()
            
            # Initialize detection parameters
            self.detection_threshold = 100000  # $100k minimum
            
            # Initialize alert callbacks list
            self.alert_callbacks = []
            
            self.initialized = True
            logger.info("Whale Detector initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing Whale Detector: {e}")
            # Continue with basic functionality
            self.initialized = True
    
    def register_alert_callback(self, callback):
        """
        Register a callback function to be called when whale activity is detected
        
        Args:
            callback: Callable function to register
        """
        if callable(callback):
            self.alert_callbacks.append(callback)
            logger.info(f"Registered alert callback: {callback.__name__}")
        else:
            logger.warning(f"Attempted to register non-callable object as callback: {callback}")
        
    def detect_whale_activity(self, 
                             transaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect potential whale activity in transaction data
        
        Args:
            transaction_data: Transaction or order book data
            
        Returns:
            Whale detection results
        """
        try:
            detection_result = {
                'whale_detected': False,
                'whale_score': 0.0,
                'whale_type': None,
                'impact_assessment': {},
                'recommended_action': 'proceed',
                'timestamp': datetime.now().isoformat()
            }
            
            # Check transaction size
            if 'amount' in transaction_data:
                amount_usd = transaction_data.get('amount_usd', transaction_data['amount'])
                
                if amount_usd > self.detection_threshold:
                    detection_result['whale_detected'] = True
                    detection_result['whale_score'] = self._calculate_whale_score(amount_usd)
                    detection_result['whale_type'] = self._classify_whale_type(amount_usd)
            
            # Check order book for large orders
            if 'order_book' in transaction_data:
                whale_orders = self._detect_whale_orders(transaction_data['order_book'])
                if whale_orders:
                    detection_result['whale_detected'] = True
                    detection_result['whale_orders'] = whale_orders
            
            # Analyze market impact
            if detection_result['whale_detected']:
                detection_result['impact_assessment'] = self._assess_market_impact(transaction_data)
                detection_result['recommended_action'] = self._get_recommended_action(
                    detection_result['impact_assessment']
                )
                
                # Store whale transaction
                self.whale_transactions.append({
                    'timestamp': datetime.now(),
                    'data': transaction_data,
                    'detection': detection_result
                })
                
                # Create alert
                self._create_whale_alert(detection_result)
            
            return detection_result
            
        except Exception as e:
            logger.error(f"Error detecting whale activity: {e}")
            return {
                'whale_detected': False,
                'whale_score': 0.0,
                'error': str(e)
            }
    
    def _calculate_whale_score(self, amount_usd: float) -> float:
        """
        Calculate whale score based on transaction size
        
        Args:
            amount_usd: Transaction amount in USD
            
        Returns:
            Whale score (0-100)
        """
        # Logarithmic scale for whale scoring
        if amount_usd < self.detection_threshold:
            return 0.0
        elif amount_usd < 500000:
            return 20 + (amount_usd - self.detection_threshold) / 400000 * 30
        elif amount_usd < 1000000:
            return 50 + (amount_usd - 500000) / 500000 * 20
        elif amount_usd < 5000000:
            return 70 + (amount_usd - 1000000) / 4000000 * 20
        else:
            return min(100, 90 + np.log10(amount_usd / 5000000) * 10)
    
    def _classify_whale_type(self, amount_usd: float) -> str:
        """
        Classify the type of whale based on transaction size
        
        Args:
            amount_usd: Transaction amount in USD
            
        Returns:
            Whale classification
        """
        if amount_usd < 250000:
            return 'baby_whale'
        elif amount_usd < 500000:
            return 'small_whale'
        elif amount_usd < 1000000:
            return 'medium_whale'
        elif amount_usd < 5000000:
            return 'large_whale'
        else:
            return 'mega_whale'
    
    def _detect_whale_orders(self, order_book: Dict) -> List[Dict]:
        """
        Detect whale orders in the order book
        
        Args:
            order_book: Order book data
            
        Returns:
            List of detected whale orders
        """
        whale_orders = []
        
        # Check bids
        if 'bids' in order_book:
            for bid in order_book['bids']:
                if isinstance(bid, dict):
                    amount = bid.get('amount', 0) * bid.get('price', 0)
                elif isinstance(bid, (list, tuple)) and len(bid) >= 2:
                    amount = bid[1] * bid[0]  # price * quantity
                else:
                    continue
                
                if amount > self.detection_threshold:
                    whale_orders.append({
                        'side': 'bid',
                        'amount_usd': amount,
                        'whale_score': self._calculate_whale_score(amount)
                    })
        
        # Check asks
        if 'asks' in order_book:
            for ask in order_book['asks']:
                if isinstance(ask, dict):
                    amount = ask.get('amount', 0) * ask.get('price', 0)
                elif isinstance(ask, (list, tuple)) and len(ask) >= 2:
                    amount = ask[1] * ask[0]  # price * quantity
                else:
                    continue
                
                if amount > self.detection_threshold:
                    whale_orders.append({
                        'side': 'ask',
                        'amount_usd': amount,
                        'whale_score': self._calculate_whale_score(amount)
                    })
        
        return whale_orders
    
    def _assess_market_impact(self, transaction_data: Dict) -> Dict[str, Any]:
        """
        Assess the potential market impact of whale activity
        
        Args:
            transaction_data: Transaction data
            
        Returns:
            Market impact assessment
        """
        impact = {
            'price_impact': 'unknown',
            'liquidity_impact': 'unknown',
            'volatility_impact': 'unknown',
            'manipulation_risk': 'low',
            'front_running_risk': 'low'
        }
        
        amount_usd = transaction_data.get('amount_usd', transaction_data.get('amount', 0))
        
        # Price impact assessment
        if amount_usd > 5000000:
            impact['price_impact'] = 'severe'
            impact['manipulation_risk'] = 'high'
        elif amount_usd > 1000000:
            impact['price_impact'] = 'high'
            impact['manipulation_risk'] = 'medium'
        elif amount_usd > 500000:
            impact['price_impact'] = 'moderate'
        else:
            impact['price_impact'] = 'low'
        
        # Liquidity impact
        if 'liquidity' in transaction_data:
            liquidity = transaction_data['liquidity']
            if liquidity > 0:
                impact_ratio = amount_usd / liquidity
                if impact_ratio > 0.5:
                    impact['liquidity_impact'] = 'severe'
                elif impact_ratio > 0.2:
                    impact['liquidity_impact'] = 'high'
                elif impact_ratio > 0.1:
                    impact['liquidity_impact'] = 'moderate'
                else:
                    impact['liquidity_impact'] = 'low'
        
        # Volatility impact
        if amount_usd > 1000000:
            impact['volatility_impact'] = 'high'
        elif amount_usd > 500000:
            impact['volatility_impact'] = 'moderate'
        else:
            impact['volatility_impact'] = 'low'
        
        # Front-running risk
        if 'pending' in transaction_data and transaction_data['pending']:
            impact['front_running_risk'] = 'high' if amount_usd > 500000 else 'medium'
        
        return impact
    
    def _get_recommended_action(self, impact_assessment: Dict) -> str:
        """
        Get recommended action based on impact assessment
        
        Args:
            impact_assessment: Market impact assessment
            
        Returns:
            Recommended action
        """
        # High risk conditions
        if (impact_assessment.get('manipulation_risk') == 'high' or
            impact_assessment.get('front_running_risk') == 'high'):
            return 'avoid'
        
        # Severe impact
        if (impact_assessment.get('price_impact') == 'severe' or
            impact_assessment.get('liquidity_impact') == 'severe'):
            return 'wait'
        
        # High impact
        if (impact_assessment.get('price_impact') == 'high' or
            impact_assessment.get('liquidity_impact') == 'high'):
            return 'proceed_with_caution'
        
        # Moderate impact
        if (impact_assessment.get('price_impact') == 'moderate' or
            impact_assessment.get('volatility_impact') == 'high'):
            return 'monitor'
        
        return 'proceed'
    
    def _create_whale_alert(self, detection_result: Dict):
        """
        Create an alert for whale detection
        
        Args:
            detection_result: Whale detection results
        """
        alert = {
            'timestamp': datetime.now().isoformat(),
            'type': 'whale_detected',
            'severity': self._get_alert_severity(detection_result),
            'whale_type': detection_result.get('whale_type'),
            'whale_score': detection_result.get('whale_score'),
            'recommended_action': detection_result.get('recommended_action'),
            'message': self._generate_alert_message(detection_result)
        }
        
        self.alerts.append(alert)
        logger.warning(f"Whale Alert: {alert['message']}")
    
    def _get_alert_severity(self, detection_result: Dict) -> str:
        """Get alert severity based on whale score"""
        score = detection_result.get('whale_score', 0)
        
        if score >= 80:
            return 'critical'
        elif score >= 60:
            return 'high'
        elif score >= 40:
            return 'medium'
        else:
            return 'low'
    
    def _generate_alert_message(self, detection_result: Dict) -> str:
        """Generate alert message"""
        whale_type = detection_result.get('whale_type', 'unknown')
        score = detection_result.get('whale_score', 0)
        action = detection_result.get('recommended_action', 'monitor')
        
        return f"{whale_type.replace('_', ' ').title()} detected (score: {score:.1f}). Recommended action: {action}"
    
    def analyze_whale_patterns(self, 
                              time_window: timedelta = timedelta(hours=24)) -> Dict[str, Any]:
        """
        Analyze whale activity patterns over time
        
        Args:
            time_window: Time window for analysis
            
        Returns:
            Pattern analysis results
        """
        cutoff_time = datetime.now() - time_window
        recent_whales = [
            w for w in self.whale_transactions 
            if w['timestamp'] > cutoff_time
        ]
        
        if not recent_whales:
            return {
                'whale_count': 0,
                'total_volume': 0,
                'patterns': [],
                'trend': 'no_activity'
            }
        
        # Analyze patterns
        whale_types = [w['detection']['whale_type'] for w in recent_whales]
        whale_scores = [w['detection']['whale_score'] for w in recent_whales]
        
        patterns = []
        
        # Check for accumulation pattern
        if len(recent_whales) > 5:
            patterns.append('accumulation')
        
        # Check for coordinated activity
        timestamps = [w['timestamp'] for w in recent_whales]
        if len(timestamps) > 2:
            time_diffs = [
                (timestamps[i+1] - timestamps[i]).total_seconds() 
                for i in range(len(timestamps)-1)
            ]
            if np.std(time_diffs) < 300:  # Within 5 minutes
                patterns.append('coordinated')
        
        # Determine trend
        if len(whale_scores) > 1:
            score_trend = np.polyfit(range(len(whale_scores)), whale_scores, 1)[0]
            trend = 'increasing' if score_trend > 0 else 'decreasing' if score_trend < 0 else 'stable'
        else:
            trend = 'insufficient_data'
        
        return {
            'whale_count': len(recent_whales),
            'total_volume': sum(w['data'].get('amount_usd', 0) for w in recent_whales),
            'average_score': np.mean(whale_scores),
            'dominant_type': max(set(whale_types), key=whale_types.count),
            'patterns': patterns,
            'trend': trend,
            'alerts_generated': len([a for a in self.alerts if datetime.fromisoformat(a['timestamp']) > cutoff_time])
        }
    
    def get_recent_alerts(self, limit: int = 10) -> List[Dict]:
        """
        Get recent whale alerts
        
        Args:
            limit: Maximum number of alerts to return
            
        Returns:
            List of recent alerts
        """
        return sorted(
            self.alerts,
            key=lambda x: x['timestamp'],
            reverse=True
        )[:limit]
    
    def is_safe_to_trade(self) -> Tuple[bool, str]:
        """
        Check if it's safe to trade based on whale activity
        
        Returns:
            Tuple of (is_safe, reason)
        """
        # Check recent whale activity
        recent_analysis = self.analyze_whale_patterns(timedelta(hours=1))
        
        if recent_analysis['whale_count'] == 0:
            return True, "No recent whale activity detected"
        
        if 'coordinated' in recent_analysis.get('patterns', []):
            return False, "Coordinated whale activity detected - possible manipulation"
        
        if recent_analysis.get('average_score', 0) > 80:
            return False, "Mega whale activity detected - high market impact risk"
        
        if recent_analysis['whale_count'] > 10:
            return False, "Excessive whale activity - market instability"
        
        if recent_analysis.get('trend') == 'increasing':
            return False, "Increasing whale activity - wait for stabilization"
        
        return True, "Whale activity within acceptable parameters"
    
    async def get_whale_statistics(self) -> Dict[str, Any]:
        """
        Get comprehensive whale activity statistics
        """
        now = datetime.now()
        
        # Calculate 24h stats
        cutoff_24h = now - timedelta(hours=24)
        whales_24h = [
            w for w in self.whale_transactions 
            if w['timestamp'] > cutoff_24h
        ]
        
        # Calculate volumes
        total_volume_24h = sum(
            w['data'].get('amount_usd', 0) 
            for w in whales_24h
        ) if whales_24h else 0
        
        # Get unique addresses
        unique_addresses = set()
        for w in self.whale_transactions:
            if 'address' in w.get('data', {}):
                unique_addresses.add(w['data']['address'])
        
        return {
            'active_whales_24h': len(whales_24h),
            'total_volume_24h': total_volume_24h,
            'total_whales': len(unique_addresses),
            'average_transaction_size': total_volume_24h / max(len(whales_24h), 1),
            'last_update': now.isoformat(),
            'alerts_24h': len([
                a for a in self.alerts 
                if datetime.fromisoformat(a['timestamp']) > cutoff_24h
            ])
        }
    
    async def detect_whale_transaction(self, tx_data: Dict) -> Optional[WhaleTransaction]:
        """
        Detect if a transaction is from a whale
        """
        # Check transaction size
        amount_usd = tx_data.get('amount_usd', tx_data.get('value', 0))
        
        if amount_usd > self.detection_threshold:
            whale_tx = WhaleTransaction(
                timestamp=datetime.now(),
                address=tx_data.get('from', 'unknown'),
                amount=tx_data.get('amount', amount_usd),
                amount_usd=amount_usd,
                transaction_type=tx_data.get('type', 'transfer'),
                token=tx_data.get('token', 'ETH'),
                whale_type=self._classify_whale_type(amount_usd),
                whale_score=self._calculate_whale_score(amount_usd),
                impact_assessment=self._assess_market_impact({'amount_usd': amount_usd})
            )
            
            # Store transaction
            self.whale_transactions.append({
                'timestamp': datetime.now(),
                'data': tx_data,
                'whale_tx': whale_tx
            })
            
            # Trigger callbacks
            for callback in self.alert_callbacks:
                try:
                    await callback({
                        'type': 'whale_detected',
                        'whale_tx': whale_tx,
                        'timestamp': datetime.now().isoformat()
                    })
                except Exception as e:
                    logger.error(f"Error in alert callback: {e}")
            
            return whale_tx
        
        return None
    
    async def predict_whale_impact(
        self, 
        whale_tx: WhaleTransaction, 
        market_data: Dict
    ) -> Dict[str, float]:
        """
        Predict the market impact of a whale transaction
        """
        impact = {
            'price_impact': 0.0,
            'recovery_time': 0.0,
            'volatility_increase': 0.0,
            'liquidity_impact': 0.0
        }
        
        # Calculate price impact based on transaction size
        market_cap_estimate = market_data.get('price', 100) * 1000000  # Simplified
        impact_ratio = whale_tx.amount_usd / market_cap_estimate
        
        if whale_tx.transaction_type == 'sell':
            impact['price_impact'] = -min(impact_ratio * 100, 10)  # Max -10%
        elif whale_tx.transaction_type == 'buy':
            impact['price_impact'] = min(impact_ratio * 100, 10)  # Max +10%
        
        # Estimate recovery time (hours)
        impact['recovery_time'] = abs(impact['price_impact']) * 2
        
        # Volatility increase
        impact['volatility_increase'] = abs(impact['price_impact']) * 0.5
        
        # Liquidity impact
        impact['liquidity_impact'] = -abs(impact['price_impact']) * 0.3
        
        return impact
