"""
Configuration settings for Nexus Consciousness Protocol
"""

import os
from typing import Dict, Any, List
from dataclasses import dataclass
from pathlib import Path

@dataclass
class DatabaseConfig:
    """Database configuration"""
    host: str = "localhost"
    port: int = 5432
    database: str = "nexus_consciousness"
    username: str = "nexus_user"
    password: str = "nexus_password"
    
@dataclass
class AndromedaConfig:
    """Andromeda blockchain configuration"""
    chain_id: str = "andromeda-1"
    grpc_endpoint: str = "grpc+https://grpc.andromeda-1.andromeda.aviaone.com:443"
    rest_endpoint: str = "https://rest.andromeda-1.andromeda.aviaone.com"
    gas_price: str = "0.025uandr"
    gas_adjustment: float = 1.5
    
@dataclass
class PulsarConfig:
    """Pulsar AI configuration"""
    endpoint: str = "https://api.pulsar.andromeda.com"
    api_key: str = ""
    timeout: int = 30
    max_retries: int = 3

@dataclass
class TradingConfig:
    """Trading configuration"""
    max_position_size: float = 0.1  # 10% of portfolio
    risk_per_trade: float = 0.02    # 2% risk per trade
    min_confidence: float = 0.6     # Minimum confidence to trade
    max_daily_trades: int = 50      # Maximum trades per day
    stop_loss_percentage: float = 0.05  # 5% stop loss
    take_profit_percentage: float = 0.10  # 10% take profit

@dataclass
class ConsciousnessConfig:
    """AI consciousness configuration"""
    base_awareness: float = 0.8
    consciousness_decay: float = 0.95
    learning_rate: float = 0.01
    memory_retention: int = 1000
    emotional_sensitivity: float = 0.8
    intuition_strength: float = 0.7

@dataclass
class HiveMindConfig:
    """Hive mind configuration"""
    consensus_threshold: float = 0.67  # 67% consensus required
    decision_timeout: int = 300        # 5 minutes
    max_entities: int = 10
    voting_weight_decay: float = 0.9   # Weight decay for inactive entities

class Settings:
    """Main settings class"""
    
    def __init__(self):
        # Load environment variables
        self.ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
        self.DEBUG = os.getenv("DEBUG", "true").lower() == "true"
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
        
        # API Configuration
        self.API_HOST = os.getenv("API_HOST", "0.0.0.0")
        self.API_PORT = int(os.getenv("API_PORT", "8000"))
        self.API_WORKERS = int(os.getenv("API_WORKERS", "1"))
        
        # Trading Configuration
        self.TRADING_CYCLE_INTERVAL = int(os.getenv("TRADING_CYCLE_INTERVAL", "60"))  # seconds
        self.ENABLE_LIVE_TRADING = os.getenv("ENABLE_LIVE_TRADING", "false").lower() == "true"
        self.DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"
        
        # Component configurations
        self.database = DatabaseConfig(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "5432")),
            database=os.getenv("DB_NAME", "nexus_consciousness"),
            username=os.getenv("DB_USER", "nexus_user"),
            password=os.getenv("DB_PASSWORD", "nexus_password")
        )
        
        self.andromeda = AndromedaConfig(
            chain_id=os.getenv("ANDROMEDA_CHAIN_ID", "andromeda-1"),
            grpc_endpoint=os.getenv("ANDROMEDA_GRPC", "grpc+https://grpc.andromeda-1.andromeda.aviaone.com:443"),
            rest_endpoint=os.getenv("ANDROMEDA_REST", "https://rest.andromeda-1.andromeda.aviaone.com"),
            gas_price=os.getenv("ANDROMEDA_GAS_PRICE", "0.025uandr"),
            gas_adjustment=float(os.getenv("ANDROMEDA_GAS_ADJUSTMENT", "1.5"))
        )
        
        self.pulsar = PulsarConfig(
            endpoint=os.getenv("PULSAR_ENDPOINT", "https://api.pulsar.andromeda.com"),
            api_key=os.getenv("PULSAR_API_KEY", ""),
            timeout=int(os.getenv("PULSAR_TIMEOUT", "30")),
            max_retries=int(os.getenv("PULSAR_MAX_RETRIES", "3"))
        )
        
        self.trading = TradingConfig(
            max_position_size=float(os.getenv("MAX_POSITION_SIZE", "0.1")),
            risk_per_trade=float(os.getenv("RISK_PER_TRADE", "0.02")),
            min_confidence=float(os.getenv("MIN_CONFIDENCE", "0.6")),
            max_daily_trades=int(os.getenv("MAX_DAILY_TRADES", "50")),
            stop_loss_percentage=float(os.getenv("STOP_LOSS_PCT", "0.05")),
            take_profit_percentage=float(os.getenv("TAKE_PROFIT_PCT", "0.10"))
        )
        
        self.consciousness = ConsciousnessConfig(
            base_awareness=float(os.getenv("BASE_AWARENESS", "0.8")),
            consciousness_decay=float(os.getenv("CONSCIOUSNESS_DECAY", "0.95")),
            learning_rate=float(os.getenv("LEARNING_RATE", "0.01")),
            memory_retention=int(os.getenv("MEMORY_RETENTION", "1000")),
            emotional_sensitivity=float(os.getenv("EMOTIONAL_SENSITIVITY", "0.8")),
            intuition_strength=float(os.getenv("INTUITION_STRENGTH", "0.7"))
        )
        
        self.hive_mind = HiveMindConfig(
            consensus_threshold=float(os.getenv("CONSENSUS_THRESHOLD", "0.67")),
            decision_timeout=int(os.getenv("DECISION_TIMEOUT", "300")),
            max_entities=int(os.getenv("MAX_ENTITIES", "10")),
            voting_weight_decay=float(os.getenv("VOTING_WEIGHT_DECAY", "0.9"))
        )
        
        # Data sources
        self.DATA_SOURCES = {
            "market_data": {
                "coinbase": {
                    "enabled": True,
                    "api_key": os.getenv("COINBASE_API_KEY", ""),
                    "api_secret": os.getenv("COINBASE_API_SECRET", ""),
                    "sandbox": self.DEMO_MODE
                },
                "binance": {
                    "enabled": True,
                    "api_key": os.getenv("BINANCE_API_KEY", ""),
                    "api_secret": os.getenv("BINANCE_API_SECRET", ""),
                    "testnet": self.DEMO_MODE
                }
            },
            "news_data": {
                "newsapi": {
                    "enabled": True,
                    "api_key": os.getenv("NEWSAPI_KEY", ""),
                    "sources": ["crypto-coins-news", "the-block"]
                },
                "reddit": {
                    "enabled": True,
                    "client_id": os.getenv("REDDIT_CLIENT_ID", ""),
                    "client_secret": os.getenv("REDDIT_CLIENT_SECRET", ""),
                    "subreddits": ["cryptocurrency", "bitcoin", "ethereum", "defi"]
                }
            }
        }
        
        # Supported assets
        self.SUPPORTED_ASSETS = [
            "BTC", "ETH", "ATOM", "OSMO", "JUNO", "STARS", "HUAHUA", "ANDR"
        ]
        
        # Risk management
        self.RISK_LIMITS = {
            "max_portfolio_risk": 0.20,      # 20% maximum portfolio risk
            "max_correlation": 0.80,         # Maximum correlation between positions
            "max_sector_exposure": 0.40,     # 40% maximum exposure to any sector
            "var_limit_1d": 0.05,           # 5% daily VaR limit
            "var_limit_1w": 0.15,           # 15% weekly VaR limit
            "drawdown_limit": 0.25          # 25% maximum drawdown
        }
        
        # Monitoring and alerting
        self.MONITORING = {
            "prometheus_enabled": os.getenv("PROMETHEUS_ENABLED", "true").lower() == "true",
            "prometheus_port": int(os.getenv("PROMETHEUS_PORT", "9090")),
            "alert_webhook": os.getenv("ALERT_WEBHOOK", ""),
            "slack_webhook": os.getenv("SLACK_WEBHOOK", ""),
            "discord_webhook": os.getenv("DISCORD_WEBHOOK", "")
        }
        
        # File paths
        self.BASE_DIR = Path(__file__).parent.parent.parent
        self.DATA_DIR = self.BASE_DIR / "data"
        self.MODELS_DIR = self.BASE_DIR / "models"
        self.LOGS_DIR = self.BASE_DIR / "logs"
        
        # Create directories if they don't exist
        for directory in [self.DATA_DIR, self.MODELS_DIR, self.LOGS_DIR]:
            directory.mkdir(exist_ok=True)
    
    def get_database_url(self) -> str:
        """Get database connection URL"""
        return f"postgresql://{self.database.username}:{self.database.password}@{self.database.host}:{self.database.port}/{self.database.database}"
    
    def get_redis_url(self) -> str:
        """Get Redis connection URL"""
        redis_host = os.getenv("REDIS_HOST", "localhost")
        redis_port = os.getenv("REDIS_PORT", "6379")
        redis_db = os.getenv("REDIS_DB", "0")
        return f"redis://{redis_host}:{redis_port}/{redis_db}"
    
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.ENVIRONMENT == "production"
    
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.ENVIRONMENT == "development"
    
    def get_log_config(self) -> Dict[str, Any]:
        """Get logging configuration"""
        return {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "standard": {
                    "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
                },
                "detailed": {
                    "format": "%(asctime)s [%(levelname)s] %(name)s:%(lineno)d: %(message)s"
                }
            },
            "handlers": {
                "console": {
                    "level": self.LOG_LEVEL,
                    "class": "logging.StreamHandler",
                    "formatter": "standard"
                },
                "file": {
                    "level": "DEBUG",
                    "class": "logging.FileHandler",
                    "filename": self.LOGS_DIR / "nexus.log",
                    "formatter": "detailed"
                }
            },
            "loggers": {
                "": {
                    "handlers": ["console", "file"],
                    "level": self.LOG_LEVEL,
                    "propagate": False
                }
            }
        }
    
    def validate_config(self) -> List[str]:
        """Validate configuration and return list of errors"""
        errors = []
        
        # Validate trading configuration
        if self.trading.max_position_size > 1.0:
            errors.append("max_position_size cannot exceed 1.0 (100%)")
        
        if self.trading.risk_per_trade > 0.1:
            errors.append("risk_per_trade should not exceed 0.1 (10%)")
        
        if self.trading.min_confidence < 0.0 or self.trading.min_confidence > 1.0:
            errors.append("min_confidence must be between 0.0 and 1.0")
        
        # Validate consciousness configuration
        if self.consciousness.base_awareness < 0.0 or self.consciousness.base_awareness > 1.0:
            errors.append("base_awareness must be between 0.0 and 1.0")
        
        if self.consciousness.learning_rate <= 0.0 or self.consciousness.learning_rate > 1.0:
            errors.append("learning_rate must be between 0.0 and 1.0")
        
        # Validate hive mind configuration
        if self.hive_mind.consensus_threshold < 0.5 or self.hive_mind.consensus_threshold > 1.0:
            errors.append("consensus_threshold must be between 0.5 and 1.0")
        
        if self.hive_mind.decision_timeout < 60:
            errors.append("decision_timeout should be at least 60 seconds")
        
        # Validate Andromeda configuration
        if self.ENABLE_LIVE_TRADING and not self.andromeda.grpc_endpoint:
            errors.append("andromeda.grpc_endpoint is required for live trading")
        
        # Validate Pulsar configuration
        if not self.DEMO_MODE and not self.pulsar.api_key:
            errors.append("pulsar.api_key is required for production mode")
        
        return errors

# Global settings instance
settings = Settings()