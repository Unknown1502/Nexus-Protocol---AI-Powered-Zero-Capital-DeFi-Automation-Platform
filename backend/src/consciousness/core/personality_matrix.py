"""Personality Matrix Module for Consciousness Engine"""

import json
import numpy as np
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class PersonalityTrait:
    """Represents a single personality trait with its characteristics"""
    name: str
    value: float  # -1.0 to 1.0
    stability: float  # 0.0 to 1.0, how resistant to change
    description: str
    influences: List[str]  # list of behaviors this trait influences


class PersonalityMatrix:
    """Dynamic personality system that evolves based on experiences"""
    
    def __init__(self, personality_type: str = "balanced"):
        self.personality_type = personality_type
        self.traits: Dict[str, PersonalityTrait] = {}
        self.experience_history: List[Dict[str, Any]] = []
        self.evolution_rate = 0.1  # How quickly personality evolves
        
        # Initialize personality traits based on type
        self._initialize_personality()
        
    def _initialize_personality(self):
        """Initialize personality traits based on personality type"""
        base_traits = {
            "aggressive": {
                "risk_tolerance": 0.8,
                "confidence": 0.7,
                "impulsivity": 0.6,
                "optimism": 0.5,
                "patience": -0.3,
                "analytical": 0.4,
                "emotional_stability": 0.3,
                "adaptability": 0.5
            },
            "conservative": {
                "risk_tolerance": -0.7,
                "confidence": 0.3,
                "impulsivity": -0.6,
                "optimism": 0.2,
                "patience": 0.8,
                "analytical": 0.7,
                "emotional_stability": 0.6,
                "adaptability": 0.2
            },
            "balanced": {
                "risk_tolerance": 0.0,
                "confidence": 0.5,
                "impulsivity": 0.0,
                "optimism": 0.5,
                "patience": 0.5,
                "analytical": 0.5,
                "emotional_stability": 0.5,
                "adaptability": 0.5
            },
            "analytical": {
                "risk_tolerance": -0.2,
                "confidence": 0.6,
                "impulsivity": -0.5,
                "optimism": 0.3,
                "patience": 0.7,
                "analytical": 0.9,
                "emotional_stability": 0.8,
                "adaptability": 0.4
            },
            "intuitive": {
                "risk_tolerance": 0.3,
                "confidence": 0.7,
                "impulsivity": 0.4,
                "optimism": 0.6,
                "patience": 0.3,
                "analytical": 0.3,
                "emotional_stability": 0.5,
                "adaptability": 0.8
            }
        }
        
        # Get base values for the personality type
        base_values = base_traits.get(self.personality_type, base_traits["balanced"])
        
        # Create personality traits
        for trait_name, base_value in base_values.items():
            self.traits[trait_name] = PersonalityTrait(
                name=trait_name,
                value=base_value,
                stability=0.7,  # Default stability
                description=self._get_trait_description(trait_name),
                influences=self._get_trait_influences(trait_name)
            )
    
    def _get_trait_description(self, trait_name: str) -> str:
        """Get description for a personality trait"""
        descriptions = {
            "risk_tolerance": "Willingness to take financial risks",
            "confidence": "Self-assurance in decision making",
            "impulsivity": "Tendency to act without careful thought",
            "optimism": "General positive outlook on outcomes",
            "patience": "Ability to wait for optimal conditions",
            "analytical": "Preference for systematic analysis",
            "emotional_stability": "Resistance to emotional fluctuations",
            "adaptability": "Ability to adjust to new situations"
        }
        return descriptions.get(trait_name, "Personality trait")
    
    def _get_trait_influences(self, trait_name: str) -> List[str]:
        """Get list of behaviors influenced by this trait"""
        influences = {
            "risk_tolerance": ["position_size", "leverage_usage", "stop_loss_distance"],
            "confidence": ["trade_frequency", "conviction_level", "holding_period"],
            "impulsivity": ["entry_timing", "exit_timing", "position_adjustments"],
            "optimism": ["profit_targets", "risk_assessment", "market_outlook"],
            "patience": ["waiting_period", "entry_criteria", "exit_criteria"],
            "analytical": ["data_analysis", "pattern_recognition", "strategy_evaluation"],
            "emotional_stability": ["decision_consistency", "stress_response", "bias_resistance"],
            "adaptability": ["strategy_changes", "market_condition_response", "learning_speed"]
        }
        return influences.get(trait_name, [])
    
    async def initialize(self):
        """Initialize the personality matrix"""
        logger.info(f"🎭 Initializing personality matrix: {self.personality_type}")
        # Any async initialization can go here
        pass
    
    def get_traits(self) -> Dict[str, float]:
        """Get current personality traits as dictionary"""
        return {name: trait.value for name, trait in self.traits.items()}
    
    def get_trait(self, trait_name: str) -> Optional[float]:
        """Get specific trait value"""
        trait = self.traits.get(trait_name)
        return trait.value if trait else None
    
    def set_trait(self, trait_name: str, value: float):
        """Set specific trait value (with bounds checking)"""
        if trait_name in self.traits:
            self.traits[trait_name].value = max(-1.0, min(1.0, value))
    
    async def evolve_from_experience(self, experience: Dict[str, Any]):
        """Evolve personality traits based on experience"""
        try:
            experience_type = experience.get('type', 'neutral')
            outcome = experience.get('outcome', 'neutral')
            impact = experience.get('impact', 0.0)
            
            # Store experience
            self.experience_history.append({
                'type': experience_type,
                'outcome': outcome,
                'impact': impact,
                'timestamp': datetime.now(),
                'context': experience.get('context', {})
            })
            
            # Keep only last 100 experiences
            if len(self.experience_history) > 100:
                self.experience_history = self.experience_history[-100:]
            
            # Calculate trait adjustments based on experience
            adjustments = self._calculate_trait_adjustments(experience_type, outcome, impact)
            
            # Apply adjustments with stability factor
            for trait_name, adjustment in adjustments.items():
                if trait_name in self.traits:
                    trait = self.traits[trait_name]
                    # Stability reduces the impact of single experiences
                    effective_adjustment = adjustment * (1 - trait.stability) * self.evolution_rate
                    new_value = trait.value + effective_adjustment
                    trait.value = max(-1.0, min(1.0, new_value))
            
            logger.info(f"🧬 Personality evolved based on {experience_type} experience")
            
        except Exception as e:
            logger.error(f"❌ Error evolving personality: {e}")
    
    def _calculate_trait_adjustments(self, experience_type: str, outcome: str, impact: float) -> Dict[str, float]:
        """Calculate how experience affects each trait"""
        adjustments = {trait: 0.0 for trait in self.traits.keys()}
        
        # Define experience impact rules
        impact_rules = {
            'successful_trade': {
                'risk_tolerance': 0.1,
                'confidence': 0.15,
                'optimism': 0.1
            },
            'failed_trade': {
                'risk_tolerance': -0.1,
                'confidence': -0.1,
                'analytical': 0.05
            },
            'high_stress': {
                'emotional_stability': -0.05,
                'risk_tolerance': -0.05,
                'patience': -0.05
            },
            'calm_market': {
                'emotional_stability': 0.05,
                'patience': 0.05
            },
            'unexpected_event': {
                'adaptability': 0.1,
                'analytical': 0.05
            }
        }
        
        # Apply rules based on experience type and outcome
        if outcome == 'success':
            base_adjustments = impact_rules.get('successful_trade', {})
        elif outcome == 'failure':
            base_adjustments = impact_rules.get('failed_trade', {})
        elif experience_type == 'stress':
            base_adjustments = impact_rules.get('high_stress', {})
        elif experience_type == 'calm':
            base_adjustments = impact_rules.get('calm_market', {})
        elif experience_type == 'unexpected':
            base_adjustments = impact_rules.get('unexpected_event', {})
        else:
            base_adjustments = {}
        
        # Scale adjustments by impact
        for trait, adjustment in base_adjustments.items():
            if trait in adjustments:
                adjustments[trait] = adjustment * abs(impact)
        
        return adjustments
    
    def get_personality_summary(self) -> Dict[str, Any]:
        """Get summary of current personality state"""
        return {
            'type': self.personality_type,
            'traits': self.get_traits(),
            'dominant_traits': self._get_dominant_traits(),
            'evolution_history': len(self.experience_history),
            'stability_levels': {name: trait.stability for name, trait in self.traits.items()}
        }
    
    def _get_dominant_traits(self) -> List[str]:
        """Get list of most prominent traits (absolute value > 0.5)"""
        return [name for name, trait in self.traits.items() if abs(trait.value) > 0.5]
    
    def get_behavioral_influence(self, behavior: str) -> Dict[str, float]:
        """Get personality influence on specific behavior"""
        influences = {}
        
        for trait_name, trait in self.traits.items():
            if behavior in trait.influences:
                influences[trait_name] = trait.value
        
        return influences
    
    def reset_to_base(self):
        """Reset personality to base state for the type"""
        self._initialize_personality()
        self.experience_history.clear()
    
    def export_personality(self) -> Dict[str, Any]:
        """Export personality state for persistence"""
        return {
            'type': self.personality_type,
            'traits': {
                name: {
                    'value': trait.value,
                    'stability': trait.stability,
                    'description': trait.description
                }
                for name, trait in self.traits.items()
            },
            'experience_history': self.experience_history
        }
    
    def import_personality(self, data: Dict[str, Any]):
        """Import personality state from persistence"""
        self.personality_type = data.get('type', 'balanced')
        self.experience_history = data.get('experience_history', [])
        
        # Import traits
        traits_data = data.get('traits', {})
        for trait_name, trait_info in traits_data.items():
            if trait_name in self.traits:
                self.traits[trait_name].value = trait_info.get('value', 0.0)
                self.traits[trait_name].stability = trait_info.get('stability', 0.7)
    
    def get_compatibility_score(self, other_personality: 'PersonalityMatrix') -> float:
        """Calculate compatibility score with another personality"""
        try:
            traits1 = self.get_traits()
            traits2 = other_personality.get_traits()
            
            # Calculate cosine similarity
            common_traits = set(traits1.keys()) & set(traits2.keys())
            if not common_traits:
                return 0.0
            
            vec1 = np.array([traits1[t] for t in common_traits])
            vec2 = np.array([traits2[t] for t in common_traits])
            
            # Cosine similarity
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            similarity = dot_product / (norm1 * norm2)
            return (similarity + 1) / 2  # Normalize to 0-1
            
        except Exception as e:
            logger.error(f"❌ Error calculating compatibility: {e}")
            return 0.0

    async def apply_filter(self, data: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Apply personality filter to data based on current traits."""
        try:
            if context is None:
                context = {}
                
            filtered_data = {}
            
            # Ensure data is a dict
            if not isinstance(data, dict):
                data = {'value': data}
                
            # Apply risk tolerance filter
            risk_tolerance = self.get_trait('risk_tolerance') or 0.0
            if 'risk_level' in data:
                # Adjust risk level based on personality
                original_risk = data['risk_level']
                if isinstance(original_risk, (int, float)):
                    adjusted_risk = float(original_risk) * (1 + risk_tolerance * 0.5)
                    filtered_data['risk_level'] = max(0.0, min(1.0, adjusted_risk))
            
            # Apply confidence filter
            confidence = self.get_trait('confidence') or 0.5
            if 'confidence_score' in data:
                original_confidence = data['confidence_score']
                if isinstance(original_confidence, (int, float)):
                    adjusted_confidence = float(original_confidence) * (0.5 + confidence * 0.5)
                    filtered_data['confidence_score'] = max(0.0, min(1.0, adjusted_confidence))
            
            # Apply patience filter to timing
            patience = self.get_trait('patience') or 0.5
            if 'timing_urgency' in data:
                original_urgency = data['timing_urgency']
                if isinstance(original_urgency, (int, float)):
                    adjusted_urgency = float(original_urgency) * (1 - patience * 0.3)
                    filtered_data['timing_urgency'] = max(0.0, min(1.0, adjusted_urgency))
            
            # Apply analytical filter to data processing
            analytical = self.get_trait('analytical') or 0.5
            if 'data_complexity' in data:
                original_complexity = data['data_complexity']
                if isinstance(original_complexity, (int, float)):
                    adjusted_complexity = float(original_complexity) * (0.7 + analytical * 0.3)
                    filtered_data['data_complexity'] = max(0.0, min(1.0, adjusted_complexity))
            
            # Copy any remaining data
            for key, value in data.items():
                if key not in filtered_data:
                    # Ensure all values are JSON serializable
                    if isinstance(value, (int, float, str, bool, list, dict)):
                        filtered_data[key] = value
                    else:
                        filtered_data[key] = str(value)
            
            # Add personality context
            filtered_data['personality_context'] = {
                'dominant_traits': self._get_dominant_traits(),
                'personality_type': self.personality_type
            }
            
            return filtered_data
            
        except Exception as e:
            logger.error(f"❌ Error applying personality filter: {e}")
            return data
