"""
Performance Monitor with Model Degradation Tracking
Monitors AI model performance and switches to fallback when needed
"""

import time
import json
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging
from dataclasses import dataclass, asdict
import asyncio
from collections import deque

logger = logging.getLogger(__name__)

@dataclass
class ModelMetrics:
    """Metrics for a single model"""
    model_name: str
    timestamp: datetime
    accuracy: float
    latency_ms: float
    predictions_count: int
    errors_count: int
    confidence_avg: float
    drift_score: float

@dataclass
class PerformanceAlert:
    """Performance degradation alert"""
    model_name: str
    alert_type: str  # 'accuracy_drop', 'high_latency', 'drift_detected', 'error_spike'
    severity: str  # 'low', 'medium', 'high', 'critical'
    message: str
    timestamp: datetime
    metrics: Dict

class PerformanceMonitor:
    """
    Monitors AI model performance and triggers fallback when needed
    """
    
    def __init__(self, fallback_threshold: float = 0.6):
        self.fallback_threshold = fallback_threshold
        self.metrics_history = {
            'liquidity_predictor': deque(maxlen=1000),
            'profit_predictor': deque(maxlen=1000),
            'whale_detector': deque(maxlen=1000),
            'gas_optimizer': deque(maxlen=1000)
        }
        
        self.baseline_metrics = {}
        self.current_metrics = {}
        self.fallback_active = {}
        self.alerts = deque(maxlen=100)
        
        # Performance thresholds
        self.thresholds = {
            'accuracy_min': 0.6,
            'latency_max_ms': 100,
            'error_rate_max': 0.1,
            'drift_max': 0.3
        }
        
        # Initialize fallback states
        for model in self.metrics_history.keys():
            self.fallback_active[model] = False
        
        # Monitoring state
        self.monitoring_active = True
        self.monitoring_task = None
        
        # Persistence
        self.metrics_file = Path("backend/monitoring/performance_metrics.json")
        self.metrics_file.parent.mkdir(exist_ok=True)
        
    async def start_monitoring(self):
        """Start continuous performance monitoring"""
        logger.info("Starting performance monitoring...")
        self.monitoring_active = True
        self.monitoring_task = asyncio.create_task(self._monitoring_loop())
        
    async def stop_monitoring(self):
        """Stop performance monitoring"""
        logger.info("Stopping performance monitoring...")
        self.monitoring_active = False
        if self.monitoring_task:
            await self.monitoring_task
    
    async def _monitoring_loop(self):
        """Main monitoring loop"""
        while self.monitoring_active:
            try:
                # Check each model's performance
                for model_name in self.metrics_history.keys():
                    await self._check_model_performance(model_name)
                
                # Save metrics periodically
                self._save_metrics()
                
                # Sleep before next check
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
                await asyncio.sleep(60)
    
    async def _check_model_performance(self, model_name: str):
        """Check a specific model's performance"""
        if model_name not in self.metrics_history:
            return
        
        history = list(self.metrics_history[model_name])
        if len(history) < 10:
            return  # Not enough data
        
        # Calculate recent performance
        recent_metrics = history[-10:]
        
        avg_accuracy = np.mean([m.accuracy for m in recent_metrics])
        avg_latency = np.mean([m.latency_ms for m in recent_metrics])
        error_rate = np.mean([m.errors_count / max(m.predictions_count, 1) for m in recent_metrics])
        avg_drift = np.mean([m.drift_score for m in recent_metrics])
        
        # Check for degradation
        alerts = []
        
        if avg_accuracy < self.thresholds['accuracy_min']:
            alerts.append(PerformanceAlert(
                model_name=model_name,
                alert_type='accuracy_drop',
                severity='high' if avg_accuracy < 0.5 else 'medium',
                message=f"Accuracy dropped to {avg_accuracy:.2%}",
                timestamp=datetime.now(),
                metrics={'accuracy': avg_accuracy}
            ))
        
        if avg_latency > self.thresholds['latency_max_ms']:
            alerts.append(PerformanceAlert(
                model_name=model_name,
                alert_type='high_latency',
                severity='medium',
                message=f"Latency increased to {avg_latency:.1f}ms",
                timestamp=datetime.now(),
                metrics={'latency_ms': avg_latency}
            ))
        
        if error_rate > self.thresholds['error_rate_max']:
            alerts.append(PerformanceAlert(
                model_name=model_name,
                alert_type='error_spike',
                severity='high',
                message=f"Error rate at {error_rate:.2%}",
                timestamp=datetime.now(),
                metrics={'error_rate': error_rate}
            ))
        
        if avg_drift > self.thresholds['drift_max']:
            alerts.append(PerformanceAlert(
                model_name=model_name,
                alert_type='drift_detected',
                severity='critical' if avg_drift > 0.5 else 'high',
                message=f"Model drift detected: {avg_drift:.2f}",
                timestamp=datetime.now(),
                metrics={'drift_score': avg_drift}
            ))
        
        # Process alerts
        for alert in alerts:
            self.alerts.append(alert)
            await self._handle_alert(alert)
        
        # Decide on fallback
        should_fallback = (
            avg_accuracy < self.fallback_threshold or
            error_rate > 0.2 or
            avg_drift > 0.4
        )
        
        if should_fallback and not self.fallback_active[model_name]:
            await self._activate_fallback(model_name)
        elif not should_fallback and self.fallback_active[model_name]:
            await self._deactivate_fallback(model_name)
    
    async def _handle_alert(self, alert: PerformanceAlert):
        """Handle performance alert"""
        logger.warning(f"Performance Alert: {alert.model_name} - {alert.message}")
        
        # Send notifications based on severity
        if alert.severity in ['high', 'critical']:
            # In production, send email/SMS/Slack notification
            logger.critical(f"CRITICAL ALERT: {alert.model_name} - {alert.message}")
    
    async def _activate_fallback(self, model_name: str):
        """Activate fallback logic for a model"""
        logger.warning(f"Activating fallback for {model_name}")
        self.fallback_active[model_name] = True
        
        # Notify the system to use fallback
        await self._notify_fallback_activation(model_name)
    
    async def _deactivate_fallback(self, model_name: str):
        """Deactivate fallback logic for a model"""
        logger.info(f"Deactivating fallback for {model_name}")
        self.fallback_active[model_name] = False
        
        # Notify the system to resume AI
        await self._notify_fallback_deactivation(model_name)
    
    async def _notify_fallback_activation(self, model_name: str):
        """Notify system about fallback activation"""
        # This would integrate with the main system
        pass
    
    async def _notify_fallback_deactivation(self, model_name: str):
        """Notify system about fallback deactivation"""
        # This would integrate with the main system
        pass
    
    def record_prediction(
        self,
        model_name: str,
        prediction: any,
        actual: Optional[any] = None,
        latency_ms: float = 0,
        confidence: float = 0
    ):
        """Record a model prediction for monitoring"""
        if model_name not in self.metrics_history:
            return
        
        # Get current metrics or create new
        if model_name not in self.current_metrics:
            self.current_metrics[model_name] = {
                'predictions': [],
                'actuals': [],
                'latencies': [],
                'confidences': [],
                'errors': 0,
                'start_time': time.time()
            }
        
        metrics = self.current_metrics[model_name]
        metrics['predictions'].append(prediction)
        if actual is not None:
            metrics['actuals'].append(actual)
        metrics['latencies'].append(latency_ms)
        metrics['confidences'].append(confidence)
        
        # Aggregate metrics every 100 predictions
        if len(metrics['predictions']) >= 100:
            self._aggregate_metrics(model_name)
    
    def _aggregate_metrics(self, model_name: str):
        """Aggregate and store metrics"""
        metrics = self.current_metrics[model_name]
        
        # Calculate accuracy if we have actuals
        accuracy = 0
        if metrics['actuals']:
            correct = sum(1 for p, a in zip(metrics['predictions'], metrics['actuals']) if p == a)
            accuracy = correct / len(metrics['actuals'])
        
        # Calculate drift (simplified - compare to baseline)
        drift_score = 0
        if model_name in self.baseline_metrics:
            baseline_acc = self.baseline_metrics[model_name].get('accuracy', 0.7)
            drift_score = abs(baseline_acc - accuracy)
        
        # Create metrics object
        model_metrics = ModelMetrics(
            model_name=model_name,
            timestamp=datetime.now(),
            accuracy=accuracy,
            latency_ms=np.mean(metrics['latencies']) if metrics['latencies'] else 0,
            predictions_count=len(metrics['predictions']),
            errors_count=metrics['errors'],
            confidence_avg=np.mean(metrics['confidences']) if metrics['confidences'] else 0,
            drift_score=drift_score
        )
        
        # Store metrics
        self.metrics_history[model_name].append(model_metrics)
        
        # Reset current metrics
        self.current_metrics[model_name] = {
            'predictions': [],
            'actuals': [],
            'latencies': [],
            'confidences': [],
            'errors': 0,
            'start_time': time.time()
        }
    
    def record_error(self, model_name: str, error: Exception):
        """Record a model error"""
        if model_name in self.current_metrics:
            self.current_metrics[model_name]['errors'] += 1
        
        logger.error(f"Model error in {model_name}: {error}")
    
    def get_model_status(self, model_name: str) -> Dict:
        """Get current status of a model"""
        if model_name not in self.metrics_history:
            return {'status': 'unknown'}
        
        history = list(self.metrics_history[model_name])
        if not history:
            return {'status': 'no_data'}
        
        recent = history[-1] if history else None
        
        return {
            'status': 'fallback' if self.fallback_active.get(model_name, False) else 'active',
            'accuracy': recent.accuracy if recent else 0,
            'latency_ms': recent.latency_ms if recent else 0,
            'drift_score': recent.drift_score if recent else 0,
            'last_update': recent.timestamp.isoformat() if recent else None,
            'fallback_active': self.fallback_active.get(model_name, False)
        }
    
    def get_all_statuses(self) -> Dict:
        """Get status of all models"""
        return {
            model: self.get_model_status(model)
            for model in self.metrics_history.keys()
        }
    
    def get_recent_alerts(self, limit: int = 10) -> List[Dict]:
        """Get recent performance alerts"""
        alerts = list(self.alerts)[-limit:]
        return [
            {
                'model': alert.model_name,
                'type': alert.alert_type,
                'severity': alert.severity,
                'message': alert.message,
                'timestamp': alert.timestamp.isoformat(),
                'metrics': alert.metrics
            }
            for alert in alerts
        ]
    
    def set_baseline(self, model_name: str, metrics: Dict):
        """Set baseline metrics for drift detection"""
        self.baseline_metrics[model_name] = metrics
    
    def _save_metrics(self):
        """Save metrics to file"""
        try:
            data = {
                'timestamp': datetime.now().isoformat(),
                'models': {},
                'alerts': self.get_recent_alerts(50)
            }
            
            for model_name, history in self.metrics_history.items():
                if history:
                    recent = list(history)[-10:]
                    data['models'][model_name] = [
                        {
                            'timestamp': m.timestamp.isoformat(),
                            'accuracy': m.accuracy,
                            'latency_ms': m.latency_ms,
                            'drift_score': m.drift_score,
                            'predictions_count': m.predictions_count,
                            'errors_count': m.errors_count
                        }
                        for m in recent
                    ]
            
            with open(self.metrics_file, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Failed to save metrics: {e}")
    
    def load_metrics(self):
        """Load metrics from file"""
        try:
            if self.metrics_file.exists():
                with open(self.metrics_file, 'r') as f:
                    data = json.load(f)
                    # Process loaded data if needed
                    logger.info("Metrics loaded from file")
        except Exception as e:
            logger.error(f"Failed to load metrics: {e}")

# Singleton instance
performance_monitor = PerformanceMonitor()
