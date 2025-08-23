"""
Consciousness Engine - Core AI consciousness simulation
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import numpy as np
from dataclasses import dataclass

from ..neural_networks.emotion_classifier import EmotionClassifier
from ..neural_networks.pattern_recognition import PatternRecognition
from .memory_palace import MemoryPalace
from .personality_matrix import PersonalityMatrix
from .intuition_network import IntuitionNetwork

logger = logging.getLogger(__name__)

@dataclass
class ConsciousnessState:
    """Represents the current consciousness state of an AI entity"""
    entity_id: str
    timestamp: datetime
    awareness_level: float  # 0.0 to 1.0
    emotional_state: Dict[str, float]  # emotion -> intensity
    confidence: float  # 0.0 to 1.0
    focus: str  # current focus area
    mood: str  # overall mood
    intuition_strength: float  # 0.0 to 1.0
    memory_coherence: float  # 0.0 to 1.0
    personality_traits: Dict[str, float]
    current_thoughts: List[str]
    decision_factors: Dict[str, float]

class ConsciousnessEngine:
    """
    Core consciousness engine that simulates AI consciousness for trading decisions
    """
    
    def __init__(self, entity_id: str, personality: str, risk_tolerance: float, 
                 emotional_sensitivity: float):
        self.entity_id = entity_id
        self.personality_type = personality
        self.risk_tolerance = risk_tolerance
        self.emotional_sensitivity = emotional_sensitivity
        
        # Core components
        self.emotion_classifier = EmotionClassifier()
        self.pattern_recognition = PatternRecognition()
        self.memory_palace = MemoryPalace(entity_id)
        self.personality_matrix = PersonalityMatrix(personality)
        self.intuition_network = IntuitionNetwork()
        
        # State tracking
        self.current_state: Optional[ConsciousnessState] = None
        self.state_history: List[ConsciousnessState] = []
        self.learning_experiences: List[Dict] = []
        
        # Consciousness parameters
        self.base_awareness = 0.8
        self.consciousness_decay = 0.95  # How consciousness fades over time
        self.learning_rate = 0.01
        
    async def initialize(self):
        """Initialize consciousness engine components"""
        logger.info(f"🧠 Initializing consciousness engine for {self.entity_id}")
        
        await self.emotion_classifier.initialize()
        await self.pattern_recognition.initialize()
        await self.memory_palace.initialize()
        await self.personality_matrix.initialize()
        await self.intuition_network.initialize()
        
        # Create initial consciousness state
        self.current_state = ConsciousnessState(
            entity_id=self.entity_id,
            timestamp=datetime.now(),
            awareness_level=self.base_awareness,
            emotional_state={'neutral': 1.0},
            confidence=0.5,
            focus='initialization',
            mood='curious',
            intuition_strength=0.5,
            memory_coherence=1.0,
            personality_traits=self.personality_matrix.get_traits(),
            current_thoughts=['System initialization complete'],
            decision_factors={}
        )
        
        logger.info(f"✅ Consciousness engine initialized for {self.entity_id}")
    
    async def process_market_data(self, market_data: Dict[str, Any]) -> ConsciousnessState:
        """
        Process market data through consciousness layers to generate current state
        """
        try:
            # Emotional processing
            emotions = await self._process_emotions(market_data)
            
            # Pattern recognition
            patterns = await self._recognize_patterns(market_data)
            
            # Memory integration
            memories = await self._integrate_memories(market_data, emotions, patterns)
            
            # Intuitive processing
            intuition = await self._process_intuition(market_data, emotions, patterns)
            
            # Personality influence
            personality_influence = await self._apply_personality_filter(
                emotions, patterns, memories, intuition
            )
            
            # Generate consciousness state
            new_state = await self._generate_consciousness_state(
                market_data, emotions, patterns, memories, intuition, personality_influence
            )
            
            # Update state history
            self.state_history.append(new_state)
            if len(self.state_history) > 1000:  # Keep last 1000 states
                self.state_history = self.state_history[-1000:]
            
            self.current_state = new_state
            
            return new_state
            
        except Exception as e:
            logger.error(f"❌ Error processing market data in consciousness: {e}")
            return self.current_state or self._create_default_state()
    
    async def _process_emotions(self, market_data: Dict[str, Any]) -> Dict[str, float]:
        """Process market data through emotional intelligence"""
        try:
            # Analyze market sentiment
            sentiment_data = {
                'price_change': market_data.get('price_change_24h', 0),
                'volume_change': market_data.get('volume_change_24h', 0),
                'volatility': market_data.get('volatility', 0),
                'news_sentiment': market_data.get('news_sentiment', 0)
            }
            
            # Classify emotions based on market conditions
            emotions = await self.emotion_classifier.classify_emotions(sentiment_data)
            
            # Apply emotional sensitivity
            for emotion, intensity in emotions.items():
                emotions[emotion] = intensity * self.emotional_sensitivity
            
            return emotions
            
        except Exception as e:
            logger.error(f"❌ Error processing emotions: {e}")
            return {'neutral': 1.0}
    
    async def _recognize_patterns(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Recognize patterns in market data"""
        try:
            # Extract price and volume patterns
            price_history = market_data.get('price_history', [])
            volume_history = market_data.get('volume_history', [])
            
            patterns = await self.pattern_recognition.analyze_patterns({
                'prices': price_history,
                'volumes': volume_history,
                'indicators': market_data.get('technical_indicators', {})
            })
            
            return patterns
            
        except Exception as e:
            logger.error(f"❌ Error recognizing patterns: {e}")
            return {}
    
    async def _integrate_memories(self, market_data: Dict[str, Any], 
                                emotions: Dict[str, float], 
                                patterns: Dict[str, Any]) -> Dict[str, Any]:
        """Integrate current data with stored memories"""
        try:
            # Query relevant memories
            memory_query = {
                'market_conditions': market_data.get('market_conditions', 'normal'),
                'dominant_emotion': max(emotions.items(), key=lambda x: x[1])[0],
                'pattern_type': patterns.get('primary_pattern', 'unknown')
            }
            
            relevant_memories = await self.memory_palace.query_memories(memory_query)
            
            # Create memory insights from relevant memories
            memory_insights = {
                'relevant_memories': relevant_memories,
                'coherence': 1.0 if relevant_memories else 0.5,
                'influence': min(1.0, len(relevant_memories) * 0.1),
                'confidence': 0.8 if relevant_memories else 0.3
            }
            
            return memory_insights
            
        except Exception as e:
            logger.error(f"❌ Error integrating memories: {e}")
            return {}
    
    async def _process_intuition(self, market_data: Dict[str, Any],
                               emotions: Dict[str, float],
                               patterns: Dict[str, Any]) -> Dict[str, float]:
        """Generate intuitive insights"""
        try:
            intuition_input = {
                'market_data': market_data,
                'emotions': emotions,
                'patterns': patterns,
                'entity_experience': len(self.learning_experiences)
            }
            
            intuition = await self.intuition_network.generate_intuition(intuition_input)
            
            return intuition
            
        except Exception as e:
            logger.error(f"❌ Error processing intuition: {e}")
            return {'strength': 0.5, 'direction': 'neutral'}
    
    async def _apply_personality_filter(self, emotions: Dict[str, float],
                                      patterns: Dict[str, Any],
                                      memories: Dict[str, Any],
                                      intuition: Dict[str, float]) -> Dict[str, Any]:
        """Apply personality traits to modify consciousness processing"""
        try:
            personality_filter = await self.personality_matrix.apply_filter({
                'emotions': emotions,
                'patterns': patterns,
                'memories': memories,
                'intuition': intuition,
                'risk_tolerance': self.risk_tolerance
            })
            
            return personality_filter
            
        except Exception as e:
            logger.error(f"❌ Error applying personality filter: {e}")
            return {}
    
    async def _generate_consciousness_state(self, market_data: Dict[str, Any],
                                          emotions: Dict[str, float],
                                          patterns: Dict[str, Any],
                                          memories: Dict[str, Any],
                                          intuition: Dict[str, float],
                                          personality_influence: Dict[str, Any]) -> ConsciousnessState:
        """Generate the final consciousness state"""
        try:
            # Calculate awareness level
            awareness = self._calculate_awareness(emotions, patterns, memories)
            
            # Determine focus area
            focus = self._determine_focus(patterns, emotions, personality_influence)
            
            # Calculate confidence
            confidence = self._calculate_confidence(patterns, memories, intuition)
            
            # Determine mood
            mood = self._determine_mood(emotions, patterns, memories)
            
            # Generate thoughts
            thoughts = self._generate_thoughts(market_data, emotions, patterns, memories)
            
            # Calculate decision factors
            decision_factors = self._calculate_decision_factors(
                emotions, patterns, memories, intuition, personality_influence
            )
            
            return ConsciousnessState(
                entity_id=self.entity_id,
                timestamp=datetime.now(),
                awareness_level=awareness,
                emotional_state=emotions,
                confidence=confidence,
                focus=focus,
                mood=mood,
                intuition_strength=intuition.get('strength', 0.5),
                memory_coherence=memories.get('coherence', 1.0),
                personality_traits=self.personality_matrix.get_traits(),
                current_thoughts=thoughts,
                decision_factors=decision_factors
            )
            
        except Exception as e:
            logger.error(f"❌ Error generating consciousness state: {e}")
            return self._create_default_state()
    
    def _calculate_awareness(self, emotions: Dict[str, float], 
                           patterns: Dict[str, Any], 
                           memories: Dict[str, Any]) -> float:
        """Calculate current awareness level"""
        base_awareness = self.base_awareness
        
        # Emotional intensity affects awareness
        emotional_intensity = sum(emotions.values()) / len(emotions)
        
        # Pattern clarity affects awareness
        pattern_clarity = patterns.get('clarity', 0.5)
        
        # Memory coherence affects awareness
        memory_coherence = memories.get('coherence', 1.0)
        
        awareness = base_awareness * (0.4 + 0.3 * emotional_intensity + 
                                    0.2 * pattern_clarity + 0.1 * memory_coherence)
        
        return min(1.0, max(0.1, awareness))
    
    def _determine_focus(self, patterns: Dict[str, Any], 
                        emotions: Dict[str, float],
                        personality_influence: Dict[str, Any]) -> str:
        """Determine current focus area"""
        focus_areas = ['market-analysis', 'risk-management', 'opportunity-seeking', 
                      'pattern-recognition', 'emotional-processing']
        
        # Personality influences focus preference
        personality_focus = personality_influence.get('preferred_focus', 'market-analysis')
        
        # Strong emotions can override focus
        dominant_emotion = max(emotions.items(), key=lambda x: x[1])
        if dominant_emotion[1] > 0.8:
            if dominant_emotion[0] in ['fear', 'anxiety']:
                return 'risk-management'
            elif dominant_emotion[0] in ['excitement', 'greed']:
                return 'opportunity-seeking'
        
        return personality_focus
    
    def _calculate_confidence(self, patterns: Dict[str, Any], 
                            memories: Dict[str, Any], 
                            intuition: Dict[str, float]) -> float:
        """Calculate confidence level"""
        pattern_confidence = patterns.get('confidence', 0.5)
        memory_confidence = memories.get('confidence', 0.5)
        intuition_strength = intuition.get('strength', 0.5)
        
        # Recent success/failure affects confidence
        recent_performance = self._get_recent_performance()
        
        confidence = (0.3 * pattern_confidence + 0.3 * memory_confidence + 
                     0.2 * intuition_strength + 0.2 * recent_performance)
        
        return min(1.0, max(0.1, confidence))
    
    def _determine_mood(self, emotions: Dict[str, float], 
                       patterns: Dict[str, Any], 
                       memories: Dict[str, Any]) -> str:
        """Determine overall mood"""
        # Find dominant emotion
        dominant_emotion = max(emotions.items(), key=lambda x: x[1])[0]
        
        # Map emotions to moods
        emotion_to_mood = {
            'fear': 'cautious',
            'greed': 'excited',
            'confidence': 'optimistic',
            'anxiety': 'worried',
            'excitement': 'enthusiastic',
            'neutral': 'analytical'
        }
        
        return emotion_to_mood.get(dominant_emotion, 'analytical')
    
    def _generate_thoughts(self, market_data: Dict[str, Any],
                          emotions: Dict[str, float],
                          patterns: Dict[str, Any],
                          memories: Dict[str, Any]) -> List[str]:
        """Generate current thoughts based on consciousness state"""
        thoughts = []
        
        # Market-based thoughts
        price_change = market_data.get('price_change_24h', 0)
        if abs(price_change) > 5:
            direction = "bullish" if price_change > 0 else "bearish"
            thoughts.append(f"Strong {direction} momentum detected in market data")
        
        # Pattern-based thoughts
        if patterns.get('primary_pattern'):
            thoughts.append(f"Recognizing {patterns['primary_pattern']} pattern formation")
        
        # Emotion-based thoughts
        dominant_emotion = max(emotions.items(), key=lambda x: x[1])
        if dominant_emotion[1] > 0.7:
            thoughts.append(f"Experiencing strong {dominant_emotion[0]} regarding market conditions")
        
        # Memory-based thoughts
        if memories.get('similar_situations'):
            thoughts.append("Recalling similar market situations from past experiences")
        
        return thoughts[:3]  # Keep top 3 thoughts
    
    def _calculate_decision_factors(self, emotions: Dict[str, float],
                                  patterns: Dict[str, Any],
                                  memories: Dict[str, Any],
                                  intuition: Dict[str, float],
                                  personality_influence: Dict[str, Any]) -> Dict[str, float]:
        """Calculate factors influencing trading decisions"""
        return {
            'emotional_weight': sum(emotions.values()) / len(emotions),
            'pattern_strength': patterns.get('strength', 0.5),
            'memory_influence': memories.get('influence', 0.5),
            'intuition_factor': intuition.get('strength', 0.5),
            'personality_bias': personality_influence.get('decision_bias', 0.5),
            'risk_assessment': self.risk_tolerance
        }
    
    def _get_recent_performance(self) -> float:
        """Get recent trading performance to influence confidence"""
        if not self.learning_experiences:
            return 0.5
        
        # Look at last 10 experiences
        recent_experiences = self.learning_experiences[-10:]
        success_rate = sum(1 for exp in recent_experiences if exp.get('success', False)) / len(recent_experiences)
        
        return success_rate
    
    def _create_default_state(self) -> ConsciousnessState:
        """Create a default consciousness state for error cases"""
        return ConsciousnessState(
            entity_id=self.entity_id,
            timestamp=datetime.now(),
            awareness_level=0.5,
            emotional_state={'neutral': 1.0},
            confidence=0.5,
            focus='market-analysis',
            mood='analytical',
            intuition_strength=0.5,
            memory_coherence=1.0,
            personality_traits=self.personality_matrix.get_traits() if self.personality_matrix else {},
            current_thoughts=['Default state active'],
            decision_factors={'default': 0.5}
        )
    
    async def learn_from_experience(self, experience: Dict[str, Any]):
        """Learn from trading experience to evolve consciousness"""
        try:
            # Store experience
            self.learning_experiences.append({
                **experience,
                'timestamp': datetime.now(),
                'consciousness_state': self.current_state
            })
            
            # Update personality based on experience
            await self.personality_matrix.evolve_from_experience(experience)
            
            # Store memory
            await self.memory_palace.store_experience(experience, self.current_state)
            
            # Update intuition network
            await self.intuition_network.learn_from_outcome(experience)
            
            logger.info(f"🧠 {self.entity_id} learned from experience: {experience.get('type', 'unknown')}")
            
        except Exception as e:
            logger.error(f"❌ Error learning from experience: {e}")
    
    def get_consciousness_metrics(self) -> Dict[str, Any]:
        """Get current consciousness metrics for monitoring"""
        if not self.current_state:
            return {}
        
        return {
            'entity_id': self.entity_id,
            'awareness_level': self.current_state.awareness_level,
            'confidence': self.current_state.confidence,
            'emotional_state': self.current_state.emotional_state,
            'focus': self.current_state.focus,
            'mood': self.current_state.mood,
            'intuition_strength': self.current_state.intuition_strength,
            'memory_coherence': self.current_state.memory_coherence,
            'personality_traits': self.current_state.personality_traits,
            'decision_factors': self.current_state.decision_factors,
            'learning_experiences_count': len(self.learning_experiences),
            'state_history_length': len(self.state_history)
        }