"""
Advanced logging system for Nexus Consciousness Protocol
"""

import logging
import logging.config
import sys
from pathlib import Path
from typing import Dict, Any
import structlog
from datetime import datetime

def setup_logger(name: str = None) -> logging.Logger:
    """Setup structured logger for the application"""
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Get logger
    logger = structlog.get_logger(name or __name__)
    
    return logger

class ConsciousnessLogger:
    """Specialized logger for consciousness events"""
    
    def __init__(self, entity_id: str):
        self.entity_id = entity_id
        self.logger = setup_logger(f"consciousness.{entity_id}")
    
    def log_consciousness_state(self, state: Dict[str, Any]):
        """Log consciousness state change"""
        self.logger.info(
            "consciousness_state_update",
            entity_id=self.entity_id,
            awareness_level=state.get('awareness_level'),
            confidence=state.get('confidence'),
            mood=state.get('mood'),
            focus=state.get('focus'),
            emotional_state=state.get('emotional_state')
        )
    
    def log_decision(self, decision: Dict[str, Any]):
        """Log trading decision"""
        self.logger.info(
            "trading_decision",
            entity_id=self.entity_id,
            action=decision.get('action'),
            confidence=decision.get('confidence'),
            reasoning=decision.get('reasoning'),
            consciousness_factors=decision.get('consciousness_factors')
        )
    
    def log_learning_experience(self, experience: Dict[str, Any]):
        """Log learning experience"""
        self.logger.info(
            "learning_experience",
            entity_id=self.entity_id,
            experience_type=experience.get('type'),
            success=experience.get('success'),
            impact=experience.get('impact')
        )

class TradingLogger:
    """Specialized logger for trading events"""
    
    def __init__(self, entity_id: str):
        self.entity_id = entity_id
        self.logger = setup_logger(f"trading.{entity_id}")
    
    def log_trade_execution(self, trade: Dict[str, Any]):
        """Log trade execution"""
        self.logger.info(
            "trade_execution",
            entity_id=self.entity_id,
            action=trade.get('action'),
            asset=trade.get('asset'),
            quantity=trade.get('quantity'),
            price=trade.get('price'),
            success=trade.get('success')
        )
    
    def log_portfolio_update(self, portfolio: Dict[str, Any]):
        """Log portfolio update"""
        self.logger.info(
            "portfolio_update",
            entity_id=self.entity_id,
            total_value=portfolio.get('total_value'),
            unrealized_pnl=portfolio.get('unrealized_pnl'),
            positions_count=portfolio.get('positions_count')
        )
    
    def log_risk_event(self, risk_event: Dict[str, Any]):
        """Log risk management event"""
        self.logger.warning(
            "risk_event",
            entity_id=self.entity_id,
            event_type=risk_event.get('type'),
            severity=risk_event.get('severity'),
            action_taken=risk_event.get('action_taken')
        )

class HiveMindLogger:
    """Specialized logger for hive mind events"""
    
    def __init__(self):
        self.logger = setup_logger("hivemind")
    
    def log_collective_decision(self, decision: Dict[str, Any]):
        """Log collective decision"""
        self.logger.info(
            "collective_decision",
            decision_id=decision.get('decision_id'),
            action=decision.get('action'),
            consensus_reached=decision.get('consensus_reached'),
            participating_entities=decision.get('participating_entities'),
            confidence=decision.get('confidence')
        )
    
    def log_consensus_event(self, event: Dict[str, Any]):
        """Log consensus-related event"""
        self.logger.info(
            "consensus_event",
            event_type=event.get('type'),
            consensus_strength=event.get('consensus_strength'),
            entities_involved=event.get('entities_involved')
        )
    
    def log_intelligence_metrics(self, metrics: Dict[str, Any]):
        """Log collective intelligence metrics"""
        self.logger.info(
            "intelligence_metrics",
            collective_iq=metrics.get('collective_iq'),
            consensus_strength=metrics.get('consensus_strength'),
            decision_accuracy=metrics.get('decision_accuracy'),
            network_coherence=metrics.get('network_coherence')
        )

class AndromedaLogger:
    """Specialized logger for Andromeda blockchain events"""
    
    def __init__(self):
        self.logger = setup_logger("andromeda")
    
    def log_ado_interaction(self, interaction: Dict[str, Any]):
        """Log ADO interaction"""
        self.logger.info(
            "ado_interaction",
            ado_address=interaction.get('ado_address'),
            message_type=interaction.get('message_type'),
            success=interaction.get('success'),
            gas_used=interaction.get('gas_used')
        )
    
    def log_cross_chain_event(self, event: Dict[str, Any]):
        """Log cross-chain event"""
        self.logger.info(
            "cross_chain_event",
            source_chain=event.get('source_chain'),
            destination_chain=event.get('destination_chain'),
            asset=event.get('asset'),
            amount=event.get('amount'),
            status=event.get('status')
        )

class PulsarLogger:
    """Specialized logger for Pulsar AI events"""
    
    def __init__(self):
        self.logger = setup_logger("pulsar")
    
    def log_ai_enhancement(self, enhancement: Dict[str, Any]):
        """Log AI enhancement event"""
        self.logger.info(
            "ai_enhancement",
            task_type=enhancement.get('task_type'),
            input_data_size=enhancement.get('input_data_size'),
            processing_time=enhancement.get('processing_time'),
            confidence_improvement=enhancement.get('confidence_improvement')
        )
    
    def log_pattern_recognition(self, recognition: Dict[str, Any]):
        """Log pattern recognition event"""
        self.logger.info(
            "pattern_recognition",
            patterns_detected=recognition.get('patterns_detected'),
            confidence_scores=recognition.get('confidence_scores'),
            processing_time=recognition.get('processing_time')
        )

def setup_application_logging():
    """Setup application-wide logging configuration"""
    
    # Create logs directory
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    
    # Logging configuration
    logging_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "standard": {
                "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
            },
            "detailed": {
                "format": "%(asctime)s [%(levelname)s] %(name)s:%(lineno)d: %(message)s"
            },
            "json": {
                "()": "pythonjsonlogger.jsonlogger.JsonFormatter",
                "format": "%(asctime)s %(name)s %(levelname)s %(message)s"
            }
        },
        "handlers": {
            "console": {
                "level": "INFO",
                "class": "logging.StreamHandler",
                "formatter": "standard",
                "stream": sys.stdout
            },
            "file": {
                "level": "DEBUG",
                "class": "logging.handlers.RotatingFileHandler",
                "filename": logs_dir / "nexus.log",
                "maxBytes": 10485760,  # 10MB
                "backupCount": 5,
                "formatter": "detailed"
            },
            "consciousness_file": {
                "level": "DEBUG",
                "class": "logging.handlers.RotatingFileHandler",
                "filename": logs_dir / "consciousness.log",
                "maxBytes": 10485760,
                "backupCount": 5,
                "formatter": "json"
            },
            "trading_file": {
                "level": "DEBUG",
                "class": "logging.handlers.RotatingFileHandler",
                "filename": logs_dir / "trading.log",
                "maxBytes": 10485760,
                "backupCount": 5,
                "formatter": "json"
            },
            "hivemind_file": {
                "level": "DEBUG",
                "class": "logging.handlers.RotatingFileHandler",
                "filename": logs_dir / "hivemind.log",
                "maxBytes": 10485760,
                "backupCount": 5,
                "formatter": "json"
            }
        },
        "loggers": {
            "": {
                "handlers": ["console", "file"],
                "level": "INFO",
                "propagate": False
            },
            "consciousness": {
                "handlers": ["consciousness_file"],
                "level": "DEBUG",
                "propagate": True
            },
            "trading": {
                "handlers": ["trading_file"],
                "level": "DEBUG",
                "propagate": True
            },
            "hivemind": {
                "handlers": ["hivemind_file"],
                "level": "DEBUG",
                "propagate": True
            },
            "andromeda": {
                "handlers": ["file"],
                "level": "DEBUG",
                "propagate": True
            },
            "pulsar": {
                "handlers": ["file"],
                "level": "DEBUG",
                "propagate": True
            }
        }
    }
    
    # Apply logging configuration
    logging.config.dictConfig(logging_config)
    
    # Log startup message
    logger = logging.getLogger(__name__)
    logger.info("🚀 Nexus Consciousness Protocol logging system initialized")
    
    return logger