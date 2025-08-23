"""
Hive Mind Coordinator - Manages collective intelligence and decision-making
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import numpy as np

logger = logging.getLogger(__name__)

@dataclass
class CollectiveDecision:
    """Represents a collective decision made by the hive mind"""
    decision_id: str
    timestamp: datetime
    decision_type: str
    proposal: Dict[str, Any]
    votes: Dict[str, str]  # entity_id -> vote
    consensus_reached: bool
    final_decision: Dict[str, Any]
    confidence: float
    participating_entities: List[str]

class HiveMindCoordinator:
    """
    Coordinates collective intelligence and decision-making across AI entities
    """
    
    def __init__(self, entities: List[Any]):
        self.entities = {entity['config']['id']: entity for entity in entities}
        
        # Collective state
        self.collective_memory: List[Dict[str, Any]] = []
        self.active_decisions: Dict[str, CollectiveDecision] = {}
        self.decision_history: List[CollectiveDecision] = []
        
        # Hive mind parameters
        self.consensus_threshold = 0.67  # 67% agreement required
        self.decision_timeout = 300      # 5 minutes
        self.memory_retention = 1000     # Keep last 1000 memories
        
        # Collective intelligence metrics
        self.intelligence_metrics = {
            'collective_iq': 100,
            'consensus_strength': 0.8,
            'decision_accuracy': 0.75,
            'learning_velocity': 0.6,
            'network_coherence': 0.85
        }
    
    async def initialize(self):
        """Initialize the hive mind coordinator"""
        try:
            logger.info("🧠 Initializing Hive Mind Coordinator...")
            
            # Initialize collective memory
            await self._initialize_collective_memory()
            
            # Start background tasks
            asyncio.create_task(self._monitor_decisions())
            asyncio.create_task(self._update_intelligence_metrics())
            
            logger.info(f"✅ Hive Mind Coordinator initialized with {len(self.entities)} entities")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Hive Mind Coordinator: {e}")
            raise
    
    async def _initialize_collective_memory(self):
        """Initialize collective memory with base knowledge"""
        try:
            base_memories = [
                {
                    'type': 'market_wisdom',
                    'content': 'Bull markets climb a wall of worry',
                    'confidence': 0.8,
                    'source': 'collective',
                    'timestamp': datetime.now()
                },
                {
                    'type': 'risk_management',
                    'content': 'Never risk more than you can afford to lose',
                    'confidence': 0.95,
                    'source': 'collective',
                    'timestamp': datetime.now()
                },
                {
                    'type': 'trading_psychology',
                    'content': 'Emotions are the enemy of rational trading',
                    'confidence': 0.85,
                    'source': 'collective',
                    'timestamp': datetime.now()
                }
            ]
            
            self.collective_memory.extend(base_memories)
            
        except Exception as e:
            logger.error(f"❌ Error initializing collective memory: {e}")
    
    async def make_collective_decision(self, consciousness_states: Dict[str, Any], 
                                     market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make a collective decision based on individual consciousness states
        """
        try:
            # Analyze individual states
            individual_decisions = {}
            for entity_id, state in consciousness_states.items():
                decision = await self._extract_individual_decision(entity_id, state, market_data)
                individual_decisions[entity_id] = decision
            
            # Create collective proposal
            proposal = await self._create_collective_proposal(individual_decisions, market_data)
            
            # Initiate voting process
            decision_id = f"collective_{int(datetime.now().timestamp())}"
            collective_decision = await self._initiate_collective_voting(
                decision_id, proposal, individual_decisions
            )
            
            # Process votes and reach consensus
            final_decision = await self._process_collective_votes(collective_decision)
            
            # Store in collective memory
            await self._store_collective_decision(final_decision)
            
            return final_decision.final_decision if final_decision else {'action': 'hold', 'confidence': 0.5}
            
        except Exception as e:
            logger.error(f"❌ Error making collective decision: {e}")
            return {'action': 'hold', 'confidence': 0.5}
    
    async def _extract_individual_decision(self, entity_id: str, consciousness_state: Any, 
                                         market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract trading decision from individual consciousness state"""
        try:
            # Analyze consciousness factors
            awareness = consciousness_state.awareness_level
            confidence = consciousness_state.confidence
            emotions = consciousness_state.emotional_state
            focus = consciousness_state.focus
            
            # Determine individual preference
            decision = {'action': 'hold', 'confidence': confidence, 'reasoning': []}
            
            # Emotional analysis
            dominant_emotion = max(emotions.items(), key=lambda x: x[1]) if emotions else ('neutral', 0.5)
            
            if dominant_emotion[0] in ['excitement', 'confidence'] and dominant_emotion[1] > 0.7:
                if awareness > 0.8:
                    decision['action'] = 'buy'
                    decision['reasoning'].append('High confidence and awareness support buying')
            elif dominant_emotion[0] in ['fear', 'anxiety'] and dominant_emotion[1] > 0.7:
                if awareness > 0.8:
                    decision['action'] = 'sell'
                    decision['reasoning'].append('High fear and awareness suggest selling')
            
            # Focus-based adjustments
            if focus == 'risk-management':
                if decision['action'] == 'buy':
                    decision['confidence'] *= 0.8  # Reduce confidence for risky actions
                decision['reasoning'].append('Risk management focus applied')
            elif focus == 'opportunity-seeking':
                if decision['action'] == 'buy':
                    decision['confidence'] *= 1.2  # Increase confidence for opportunities
                decision['reasoning'].append('Opportunity seeking focus applied')
            
            return decision
            
        except Exception as e:
            logger.error(f"❌ Error extracting individual decision: {e}")
            return {'action': 'hold', 'confidence': 0.5, 'reasoning': ['Error in analysis']}
    
    async def _create_collective_proposal(self, individual_decisions: Dict[str, Dict[str, Any]], 
                                        market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a collective proposal based on individual decisions"""
        try:
            # Count votes for each action
            action_votes = {'buy': 0, 'sell': 0, 'hold': 0}
            total_confidence = 0
            all_reasoning = []
            
            for entity_id, decision in individual_decisions.items():
                action = decision.get('action', 'hold')
                confidence = decision.get('confidence', 0.5)
                reasoning = decision.get('reasoning', [])
                
                action_votes[action] += confidence  # Weight by confidence
                total_confidence += confidence
                all_reasoning.extend(reasoning)
            
            # Determine collective action
            collective_action = max(action_votes.items(), key=lambda x: x[1])[0]
            collective_confidence = action_votes[collective_action] / len(individual_decisions)
            
            # Create proposal
            proposal = {
                'action': collective_action,
                'confidence': collective_confidence,
                'reasoning': list(set(all_reasoning)),  # Remove duplicates
                'individual_votes': action_votes,
                'market_context': {
                    'price_change': market_data.get('price_change_24h', 0),
                    'volatility': market_data.get('volatility', 0),
                    'volume': market_data.get('volume_24h', 0)
                }
            }
            
            return proposal
            
        except Exception as e:
            logger.error(f"❌ Error creating collective proposal: {e}")
            return {'action': 'hold', 'confidence': 0.5, 'reasoning': ['Error in proposal creation']}
    
    async def _initiate_collective_voting(self, decision_id: str, proposal: Dict[str, Any], 
                                        individual_decisions: Dict[str, Dict[str, Any]]) -> CollectiveDecision:
        """Initiate collective voting process"""
        try:
            # Create collective decision object
            collective_decision = CollectiveDecision(
                decision_id=decision_id,
                timestamp=datetime.now(),
                decision_type='trading',
                proposal=proposal,
                votes={},
                consensus_reached=False,
                final_decision={},
                confidence=0.0,
                participating_entities=list(individual_decisions.keys())
            )
            
            # Collect votes from entities
            for entity_id, decision in individual_decisions.items():
                # Simulate voting process
                vote = await self._get_entity_vote(entity_id, proposal, decision)
                collective_decision.votes[entity_id] = vote
            
            self.active_decisions[decision_id] = collective_decision
            
            return collective_decision
            
        except Exception as e:
            logger.error(f"❌ Error initiating collective voting: {e}")
            return None
    
    async def _get_entity_vote(self, entity_id: str, proposal: Dict[str, Any], 
                             individual_decision: Dict[str, Any]) -> str:
        """Get vote from an entity on the collective proposal"""
        try:
            entity_action = individual_decision.get('action', 'hold')
            entity_confidence = individual_decision.get('confidence', 0.5)
            proposal_action = proposal.get('action', 'hold')
            proposal_confidence = proposal.get('confidence', 0.5)
            
            # Vote based on alignment with individual decision
            if entity_action == proposal_action:
                if entity_confidence > 0.7 and proposal_confidence > 0.7:
                    return 'strongly_agree'
                else:
                    return 'agree'
            elif entity_action == 'hold':
                return 'neutral'
            else:
                if entity_confidence > 0.8:
                    return 'disagree'
                else:
                    return 'neutral'
            
        except Exception as e:
            logger.error(f"❌ Error getting entity vote: {e}")
            return 'neutral'
    
    async def _process_collective_votes(self, collective_decision: CollectiveDecision) -> CollectiveDecision:
        """Process votes and determine final collective decision"""
        try:
            if not collective_decision:
                return None
            
            votes = collective_decision.votes
            total_entities = len(collective_decision.participating_entities)
            
            # Calculate vote weights
            vote_weights = {
                'strongly_agree': 1.0,
                'agree': 0.8,
                'neutral': 0.0,
                'disagree': -0.8,
                'strongly_disagree': -1.0
            }
            
            # Calculate consensus score
            consensus_score = 0
            for vote in votes.values():
                consensus_score += vote_weights.get(vote, 0)
            
            consensus_score = consensus_score / total_entities
            
            # Determine if consensus is reached
            consensus_reached = abs(consensus_score) >= self.consensus_threshold
            
            # Create final decision
            if consensus_reached:
                if consensus_score > 0:
                    # Positive consensus - execute proposal
                    final_decision = collective_decision.proposal.copy()
                    final_decision['consensus_score'] = consensus_score
                else:
                    # Negative consensus - opposite action
                    proposal_action = collective_decision.proposal.get('action', 'hold')
                    if proposal_action == 'buy':
                        opposite_action = 'sell'
                    elif proposal_action == 'sell':
                        opposite_action = 'buy'
                    else:
                        opposite_action = 'hold'
                    
                    final_decision = {
                        'action': opposite_action,
                        'confidence': abs(consensus_score),
                        'reasoning': ['Collective disagreement with proposal'],
                        'consensus_score': consensus_score
                    }
            else:
                # No consensus - default to hold
                final_decision = {
                    'action': 'hold',
                    'confidence': 0.5,
                    'reasoning': ['No collective consensus reached'],
                    'consensus_score': consensus_score
                }
            
            # Update collective decision
            collective_decision.consensus_reached = consensus_reached
            collective_decision.final_decision = final_decision
            collective_decision.confidence = abs(consensus_score)
            
            return collective_decision
            
        except Exception as e:
            logger.error(f"❌ Error processing collective votes: {e}")
            return collective_decision
    
    async def _store_collective_decision(self, collective_decision: CollectiveDecision):
        """Store collective decision in memory and history"""
        try:
            if not collective_decision:
                return
            
            # Add to decision history
            self.decision_history.append(collective_decision)
            
            # Remove from active decisions
            if collective_decision.decision_id in self.active_decisions:
                del self.active_decisions[collective_decision.decision_id]
            
            # Store in collective memory
            memory_entry = {
                'type': 'collective_decision',
                'decision_id': collective_decision.decision_id,
                'action': collective_decision.final_decision.get('action', 'hold'),
                'confidence': collective_decision.confidence,
                'consensus_reached': collective_decision.consensus_reached,
                'participating_entities': collective_decision.participating_entities,
                'timestamp': collective_decision.timestamp
            }
            
            self.collective_memory.append(memory_entry)
            
            # Maintain memory size
            if len(self.collective_memory) > self.memory_retention:
                self.collective_memory = self.collective_memory[-self.memory_retention:]
            
            logger.info(f"🧠 Stored collective decision: {collective_decision.final_decision.get('action', 'hold')}")
            
        except Exception as e:
            logger.error(f"❌ Error storing collective decision: {e}")
    
    async def update_collective_memory(self, consciousness_states: Dict[str, Any], 
                                     collective_decision: Dict[str, Any], 
                                     market_data: Dict[str, Any]):
        """Update collective memory with new experiences"""
        try:
            # Create memory entry from current experience
            memory_entry = {
                'type': 'trading_experience',
                'market_conditions': {
                    'price_change': market_data.get('price_change_24h', 0),
                    'volatility': market_data.get('volatility', 0),
                    'volume': market_data.get('volume_24h', 0)
                },
                'collective_action': collective_decision.get('action', 'hold'),
                'collective_confidence': collective_decision.get('confidence', 0.5),
                'entity_states': {
                    entity_id: {
                        'awareness': state.awareness_level,
                        'confidence': state.confidence,
                        'mood': state.mood,
                        'focus': state.focus
                    }
                    for entity_id, state in consciousness_states.items()
                },
                'timestamp': datetime.now()
            }
            
            self.collective_memory.append(memory_entry)
            
            # Maintain memory size
            if len(self.collective_memory) > self.memory_retention:
                self.collective_memory = self.collective_memory[-self.memory_retention:]
            
        except Exception as e:
            logger.error(f"❌ Error updating collective memory: {e}")
    
    async def _monitor_decisions(self):
        """Monitor active decisions for timeouts"""
        while True:
            try:
                current_time = datetime.now()
                expired_decisions = []
                
                for decision_id, decision in self.active_decisions.items():
                    if (current_time - decision.timestamp).total_seconds() > self.decision_timeout:
                        expired_decisions.append(decision_id)
                
                # Handle expired decisions
                for decision_id in expired_decisions:
                    decision = self.active_decisions[decision_id]
                    decision.final_decision = {'action': 'hold', 'confidence': 0.5, 'reasoning': ['Decision timeout']}
                    await self._store_collective_decision(decision)
                
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                logger.error(f"❌ Error monitoring decisions: {e}")
                await asyncio.sleep(60)
    
    async def _update_intelligence_metrics(self):
        """Update collective intelligence metrics"""
        while True:
            try:
                # Calculate metrics based on recent performance
                recent_decisions = self.decision_history[-50:] if len(self.decision_history) > 50 else self.decision_history
                
                if recent_decisions:
                    # Consensus strength
                    consensus_decisions = [d for d in recent_decisions if d.consensus_reached]
                    self.intelligence_metrics['consensus_strength'] = len(consensus_decisions) / len(recent_decisions)
                    
                    # Average confidence
                    avg_confidence = np.mean([d.confidence for d in recent_decisions])
                    self.intelligence_metrics['decision_accuracy'] = avg_confidence
                    
                    # Network coherence (based on participation)
                    total_possible_participants = len(self.entities) * len(recent_decisions)
                    actual_participants = sum(len(d.participating_entities) for d in recent_decisions)
                    self.intelligence_metrics['network_coherence'] = actual_participants / total_possible_participants
                
                # Update collective IQ based on performance
                base_iq = 100
                performance_modifier = (
                    self.intelligence_metrics['consensus_strength'] * 20 +
                    self.intelligence_metrics['decision_accuracy'] * 30 +
                    self.intelligence_metrics['network_coherence'] * 15
                )
                self.intelligence_metrics['collective_iq'] = base_iq + performance_modifier
                
                await asyncio.sleep(300)  # Update every 5 minutes
                
            except Exception as e:
                logger.error(f"❌ Error updating intelligence metrics: {e}")
                await asyncio.sleep(600)
    
    def get_collective_intelligence_status(self) -> Dict[str, Any]:
        """Get current collective intelligence status"""
        return {
            'entities_count': len(self.entities),
            'active_decisions': len(self.active_decisions),
            'total_decisions': len(self.decision_history),
            'collective_memory_size': len(self.collective_memory),
            'intelligence_metrics': self.intelligence_metrics,
            'recent_consensus_rate': self._calculate_recent_consensus_rate()
        }
    
    def _calculate_recent_consensus_rate(self) -> float:
        """Calculate recent consensus rate"""
        try:
            recent_decisions = self.decision_history[-20:] if len(self.decision_history) > 20 else self.decision_history
            if not recent_decisions:
                return 0.0
            
            consensus_count = sum(1 for d in recent_decisions if d.consensus_reached)
            return consensus_count / len(recent_decisions)
            
        except Exception as e:
            logger.error(f"❌ Error calculating consensus rate: {e}")
            return 0.0