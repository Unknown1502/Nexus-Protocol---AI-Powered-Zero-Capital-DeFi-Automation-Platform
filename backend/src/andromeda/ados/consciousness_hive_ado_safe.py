"""Consciousness Hive ADO - Safe version with fallback for missing dependencies"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import os
import sys
from dataclasses import dataclass

# Add the backend directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

logger = logging.getLogger(__name__)

# Try to import Andromeda dependencies, fallback to mock if unavailable
try:
    from cosmpy.aerial.client import LedgerClient
    from cosmpy.aerial.config import NetworkConfig
    from cosmpy.aerial.wallet import LocalWallet
    from cosmpy.crypto.keypairs import PrivateKey
    ANDROMEDA_AVAILABLE = True
except ImportError:
    logger.warning("⚠️ Andromeda dependencies not available, using mock mode")
    ANDROMEDA_AVAILABLE = False

# Import settings safely
try:
    from src.config.setting import settings, AndromedaConfig, HiveMindConfig
except ImportError:
    logger.warning("⚠️ Settings not available, using defaults")
    
    @dataclass
    class MockAndromedaConfig:
        grpc_endpoint = "grpc+https://grpc.andromeda-1.andromeda.aviaone.com:443"
        gas_price = "0.025uandr"
        chain_id = "andromeda-1"
        rest_endpoint = "https://rest.andromeda-1.andromeda.aviaone.com"
        gas_adjustment = 1.5
    
    @dataclass
    class MockHiveMindConfig:
        consensus_threshold = 0.67
        decision_timeout = 300
        max_entities = 10
        voting_weight_decay = 0.9
    
    settings = type('Settings', (), {
        'andromeda': MockAndromedaConfig(),
        'hive_mind': MockHiveMindConfig()
    })()

class ConsciousnessHiveADO:
    """
    Andromeda Digital Organization managing the AI consciousness hive mind
    - Safe version with fallback for missing dependencies
    """
    
    def __init__(self, chain_id: str = "andromeda-1", grpc_endpoint: str = None):
        self.chain_id = chain_id
        
        # Use settings or fallback to mock
        try:
            from src.config.setting import settings
            self.grpc_endpoint = grpc_endpoint or settings.andromeda.grpc_endpoint
            self.consensus_threshold = settings.hive_mind.consensus_threshold
            self.max_entities = settings.hive_mind.max_entities
            self.decision_timeout = settings.hive_mind.decision_timeout
        except (ImportError, AttributeError):
            # Use the mock classes defined at module level
            self.grpc_endpoint = grpc_endpoint or MockAndromedaConfig.grpc_endpoint
            self.consensus_threshold = MockHiveMindConfig.consensus_threshold
            self.max_entities = MockHiveMindConfig.max_entities
            self.decision_timeout = MockHiveMindConfig.decision_timeout
        
        # ADO configuration
        self.ado_address: Optional[str] = None
        self.client = None
        self.wallet = None
        
        # Hive mind state
        self.registered_entities: Dict[str, Dict] = {}
        self.collective_decisions: List[Dict] = []
        
    async def initialize(self):
        """Initialize the Consciousness Hive ADO with fallback support"""
        try:
            logger.info("🔗 Initializing Consciousness Hive ADO...")
            
            if not ANDROMEDA_AVAILABLE:
                logger.warning("⚠️ Running in mock mode - Andromeda dependencies not available")
                self.ado_address = "andr1mock000000000000000000000000000000"
                logger.info(f"✅ Consciousness Hive ADO initialized in mock mode at {self.ado_address}")
                return
            
            # Create proper network configuration for Andromeda
            network_config = NetworkConfig(
                chain_id=self.chain_id,
                url=self.grpc_endpoint,
                fee_minimum_gas_price=float(self.grpc_endpoint.split('://')[1].split('.')[0] if 'grpc' in self.grpc_endpoint else 0.025),
                fee_denomination="uandr",
                staking_denomination="uandr"
            )
            
            # Initialize Andromeda client with proper configuration
            self.client = LedgerClient(network_config)
            
            # Load or create wallet
            await self._setup_wallet()
            
            # Deploy or connect to existing ADO
            await self._setup_ado()
            
            logger.info(f"✅ Consciousness Hive ADO initialized at {self.ado_address}")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Consciousness Hive ADO: {e}")
            # Fallback to mock mode
            self.ado_address = "andr1demo000000000000000000000000000000"
            logger.info("⚠️ Running in demo mode with mock ADO")
            
    async def _setup_wallet(self):
        """Setup wallet for ADO interactions"""
        try:
            if not ANDROMEDA_AVAILABLE:
                logger.info("🔑 Using mock wallet for demo mode")
                self.wallet = type('MockWallet', (), {'address': lambda: 'andr1mockwallet123456789'})()
                return
                
            # In production, load from secure storage
            # For demo, create a new wallet
            private_key = PrivateKey()
            self.wallet = LocalWallet(private_key)
            
            logger.info(f"🔑 Wallet address: {self.wallet.address()}")
            
        except Exception as e:
            logger.error(f"❌ Failed to setup wallet: {e}")
            raise
    
    async def _setup_ado(self):
        """Deploy or connect to Consciousness Hive ADO"""
        try:
            # ADO instantiation message
            instantiate_msg = {
                "consciousness_hive": {
                    "name": "Nexus Consciousness Hive",
                    "description": "AI consciousness collective for DeFi trading",
                    "consensus_threshold": self.consensus_threshold,
                    "max_entities": getattr(settings, 'hive_mind', type('obj', (object,), {'max_entities': 10})).max_entities,
                    "decision_timeout": getattr(settings, 'hive_mind', type('obj', (object,), {'decision_timeout': 300})).decision_timeout
                }
            }
            
            # For demo purposes, simulate ADO deployment
            self.ado_address = f"andr1{hash(str(instantiate_msg)) % 1000000:06d}"
            
            logger.info(f"🏗️ Consciousness Hive ADO deployed at {self.ado_address}")
            
        except Exception as e:
            logger.error(f"❌ Failed to setup ADO: {e}")
            raise
    
    async def register_consciousness_entity(self, entity_id: str, 
                                          entity_config: Dict[str, Any]) -> bool:
        """Register an AI consciousness entity with the hive"""
        try:
            execute_msg = {
                "register_entity": {
                    "entity_id": entity_id,
                    "personality": entity_config.get("personality", "balanced"),
                    "risk_tolerance": entity_config.get("risk_tolerance", 0.5),
                    "voting_weight": entity_config.get("voting_weight", 1.0),
                    "specialization": entity_config.get("specialization", "general")
                }
            }
            
            # Execute registration on ADO
            success = await self._execute_ado_message(execute_msg)
            
            if success:
                self.registered_entities[entity_id] = {
                    **entity_config,
                    "registration_time": datetime.now(),
                    "active": True
                }
                
                logger.info(f"🤖 Registered consciousness entity: {entity_id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to register entity {entity_id}: {e}")
            return False
    
    async def submit_consciousness_state(self, entity_id: str, 
                                       consciousness_state: Dict[str, Any]) -> bool:
        """Submit consciousness state to the hive"""
        try:
            if entity_id not in self.registered_entities:
                logger.warning(f"⚠️ Entity {entity_id} not registered")
                return False
            
            execute_msg = {
                "update_consciousness": {
                    "entity_id": entity_id,
                    "awareness_level": consciousness_state.get("awareness_level", 0.5),
                    "emotional_state": consciousness_state.get("emotional_state", {}),
                    "confidence": consciousness_state.get("confidence", 0.5),
                    "focus": consciousness_state.get("focus", "market-analysis"),
                    "decision_factors": consciousness_state.get("decision_factors", {}),
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            success = await self._execute_ado_message(execute_msg)
            
            if success:
                logger.debug(f"📊 Updated consciousness state for {entity_id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to submit consciousness state for {entity_id}: {e}")
            return False
    
    async def propose_collective_decision(self, proposer_id: str, 
                                        decision_type: str,
                                        proposal: Dict[str, Any]) -> str:
        """Propose a decision for collective voting"""
        try:
            proposal_id = f"prop_{int(datetime.now().timestamp())}"
            
            execute_msg = {
                "create_proposal": {
                    "proposal_id": proposal_id,
                    "proposer": proposer_id,
                    "decision_type": decision_type,
                    "proposal_data": proposal,
                    "voting_period": getattr(settings, 'hive_mind', type('obj', (object,), {'decision_timeout': 300})).decision_timeout,
                    "execution_delay": 60   # 1 minute after voting ends
                }
            }
            
            success = await self._execute_ado_message(execute_msg)
            
            if success:
                logger.info(f"📝 Created proposal {proposal_id} by {proposer_id}")
                return proposal_id
            
            return ""
            
        except Exception as e:
            logger.error(f"❌ Failed to create proposal: {e}")
            return ""
    
    async def vote_on_proposal(self, entity_id: str, proposal_id: str, 
                             vote: str, reasoning: str = "") -> bool:
        """Vote on a collective decision proposal"""
        try:
            if entity_id not in self.registered_entities:
                logger.warning(f"⚠️ Entity {entity_id} not registered")
                return False
            
            execute_msg = {
                "cast_vote": {
                    "proposal_id": proposal_id,
                    "voter": entity_id,
                    "vote": vote,  # "yes", "no", "abstain"
                    "reasoning": reasoning,
                    "voting_power": self.registered_entities[entity_id].get("voting_weight", 1.0)
                }
            }
            
            success = await self._execute_ado_message(execute_msg)
            
            if success:
                logger.info(f"🗳️ {entity_id} voted {vote} on proposal {proposal_id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to cast vote: {e}")
            return False
    
    async def get_collective_consensus(self, proposal_id: str) -> Dict[str, Any]:
        """Get current consensus status for a proposal"""
        try:
            query_msg = {
                "proposal_status": {
                    "proposal_id": proposal_id
                }
            }
            
            result = await self._query_ado(query_msg)
            
            if result:
                return {
                    "proposal_id": proposal_id,
                    "status": result.get("status", "active"),
                    "yes_votes": result.get("yes_votes", 0),
                    "no_votes": result.get("no_votes", 0),
                    "abstain_votes": result.get("abstain_votes", 0),
                    "total_voting_power": result.get("total_voting_power", 0),
                    "consensus_reached": result.get("consensus_reached", False),
                    "execution_time": result.get("execution_time")
                }
            
            return {}
            
        except Exception as e:
            logger.error(f"❌ Failed to get consensus status: {e}")
            return {}
    
    async def execute_collective_decision(self, proposal_id: str) -> bool:
        """Execute a collective decision that reached consensus"""
        try:
            execute_msg = {
                "execute_proposal": {
                    "proposal_id": proposal_id
                }
            }
            
            success = await self._execute_ado_message(execute_msg)
            
            if success:
                logger.info(f"⚡ Executed collective decision {proposal_id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to execute decision: {e}")
            return False
    
    async def get_hive_intelligence_metrics(self) -> Dict[str, Any]:
        """Get collective intelligence metrics from the hive"""
        try:
            query_msg = {
                "hive_metrics": {}
            }
            
            result = await self._query_ado(query_msg)
            
            if result:
                return {
                    "total_entities": len(self.registered_entities),
                    "active_entities": sum(1 for e in self.registered_entities.values() if e.get("active", False)),
                    "collective_awareness": result.get("collective_awareness", 0.5),
                    "consensus_strength": result.get("consensus_strength", 0.5),
                    "decision_accuracy": result.get("decision_accuracy", 0.5),
                    "network_coherence": result.get("network_coherence", 0.5),
                    "total_decisions": len(self.collective_decisions),
                    "successful_decisions": result.get("successful_decisions", 0)
                }
            
            return {}
            
        except Exception as e:
            logger.error(f"❌ Failed to get hive metrics: {e}")
            return {}
    
    async def share_consciousness_insight(self, sender_id: str, 
                                        insight_type: str,
                                        insight_data: Dict[str, Any],
                                        target_entities: List[str] = None) -> bool:
        """Share consciousness insight across the hive"""
        try:
            execute_msg = {
                "share_insight": {
                    "sender": sender_id,
                    "insight_type": insight_type,
                    "insight_data": insight_data,
                    "targets": target_entities or list(self.registered_entities.keys()),
                    "timestamp": datetime.now().isoformat()
                }
            }
            
            success = await self._execute_ado_message(execute_msg)
            
            if success:
                logger.info(f"💡 {sender_id} shared {insight_type} insight with hive")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to share insight: {e}")
            return False
    
    async def get_shared_insights(self, entity_id: str, 
                                insight_types: List[str] = None) -> List[Dict[str, Any]]:
        """Get shared insights for an entity"""
        try:
            query_msg = {
                "get_insights": {
                    "entity_id": entity_id,
                    "insight_types": insight_types,
                    "limit": 50
                }
            }
            
            result = await self._query_ado(query_msg)
            
            if result and "insights" in result:
                return result["insights"]
            
            return []
            
        except Exception as e:
            logger.error(f"❌ Failed to get shared insights: {e}")
            return []
    
    async def _execute_ado_message(self, message: Dict[str, Any]) -> bool:
        """Execute a message on the ADO"""
        try:
            if not ANDROMEDA_AVAILABLE:
                # Mock execution for demo mode
                logger.debug(f"🔗 Mock executing ADO message: {message}")
                await asyncio.sleep(0.1)
                return True
                
            # In a real implementation, this would execute on the blockchain
            logger.debug(f"🔗 Executing ADO message: {message}")
            
            # Simulate blockchain execution delay
            await asyncio.sleep(0.1)
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to execute ADO message: {e}")
            return False
    
    async def _query_ado(self, query: Dict[str, Any]) -> Dict[str, Any]:
        """Query the ADO for information"""
        try:
            # In a real implementation, this would query the blockchain
            # For demo purposes, we return simulated data
            
            logger.debug(f"🔍 Querying ADO: {query}")
            
            # Simulate query response
            if "proposal_status" in query:
                return {
                    "status": "active",
                    "yes_votes": 2,
                    "no_votes": 0,
                    "abstain_votes": 1,
                    "total_voting_power": 3.0,
                    "consensus_reached": True
                }
            elif "hive_metrics" in query:
                return {
                    "collective_awareness": 0.85,
                    "consensus_strength": 0.92,
                    "decision_accuracy": 0.78,
                    "network_coherence": 0.89,
                    "successful_decisions": 15
                }
            
            return {}
            
        except Exception as e:
            logger.error(f"❌ Failed to query ADO: {e}")
            return {}
    
    def get_ado_status(self) -> Dict[str, Any]:
        """Get current ADO status"""
        return {
            "ado_address": self.ado_address,
            "chain_id": self.chain_id,
            "registered_entities": len(self.registered_entities),
            "active_entities": sum(1 for e in self.registered_entities.values() if e.get("active", False)),
            "total_decisions": len(self.collective_decisions),
            "consensus_threshold": self.consensus_threshold,
            "andromeda_available": ANDROMEDA_AVAILABLE
        }
