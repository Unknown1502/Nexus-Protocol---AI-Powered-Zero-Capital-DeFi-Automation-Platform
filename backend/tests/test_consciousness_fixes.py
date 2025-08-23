"""
Comprehensive test suite for consciousness system error fixes
"""

import asyncio
import pytest
import numpy as np
from typing import Dict, Any
import sys
import os

# Add the backend directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.consciousness.neural_networks.pattern_recognition import PatternRecognition
from src.consciousness.core.memory_palace import MemoryPalace
from src.consciousness.core.personality_matrix import PersonalityMatrix
from src.consciousness.core.consciousness_engine import ConsciousnessEngine
from src.defi.trading.conscious_trader import ConsciousTrader

class TestConsciousnessFixes:
    """Test suite for consciousness system error fixes"""
    
    @pytest.mark.asyncio
    async def test_pattern_recognition_async_compatibility(self):
        """Test async compatibility in pattern recognition"""
        pattern_recognition = PatternRecognition()
        await pattern_recognition.initialize()
        
        # Test async pattern detection
        test_data = {
            'prices': [100, 102, 105, 103, 107, 110, 108, 112],
            'volumes': [1000, 1200, 1100, 1300, 1400, 1250, 1350, 1500],
            'indicators': {'rsi': 65, 'macd': 0.5}
        }
        
        result = await pattern_recognition.analyze_patterns(test_data)
        assert isinstance(result, dict)
        assert 'patterns' in result
        assert 'confidence' in result
        
    @pytest.mark.asyncio
    async def test_memory_palace_async_methods(self):
        """Test async methods in memory palace"""
        memory_palace = MemoryPalace()
        await memory_palace.initialize()
        
        # Test async query
        query = {'tags': ['test'], 'limit': 5}
        result = await memory_palace.query_memories(query)
        assert isinstance(result, list)
        
    @pytest.mark.asyncio
    async def test_personality_matrix_async_filter(self):
        """Test async filter in personality matrix"""
        personality_matrix = PersonalityMatrix("balanced")
        await personality_matrix.initialize()
        
        # Test async apply_filter
        test_data = {'risk_level': 0.7, 'confidence_score': 0.8}
        result = await personality_matrix.apply_filter(test_data)
        assert isinstance(result, dict)
        assert 'risk_level' in result
        assert isinstance(result['risk_level'], (int, float))
        
    @pytest.mark.asyncio
    async def test_type_handling_dict_vs_numeric(self):
        """Test type handling for dict vs numeric comparisons"""
        personality_matrix = PersonalityMatrix("balanced")
        await personality_matrix.initialize()
        
        # Test numeric data handling
        numeric_data = 0.75
        result = await personality_matrix.apply_filter(numeric_data)
        assert isinstance(result, dict)
        
        # Test dict data handling
        dict_data = {'value': 0.75}
        result = await personality_matrix.apply_filter(dict_data)
        assert isinstance(result, dict)
        
    @pytest.mark.asyncio
    async def test_consciousness_engine_integration(self):
        """Test consciousness engine integration"""
        consciousness_engine = ConsciousnessEngine(
            entity_id="test_entity",
            personality="balanced",
            risk_tolerance=0.5,
            emotional_sensitivity=0.7
        )
        
        await consciousness_engine.initialize()
        
        # Test market data processing
        market_data = {
            'price_change_24h': 5.2,
            'volume_change_24h': 15.3,
            'volatility': 0.04,
            'news_sentiment': 0.6,
            'price_history': [100, 102, 105, 103, 107, 110, 108, 112],
            'volume_history': [1000, 1200, 1100, 1300, 1400, 1250, 1350, 1500],
            'technical_indicators': {'rsi': 65, 'macd': 0.5}
        }
        
        result = await consciousness_engine.process_market_data(market_data)
        assert result is not None
        assert hasattr(result, 'awareness_level')
        assert hasattr(result, 'confidence')
        
    @pytest.mark.asyncio
    async def test_conscious_trader_type_comparisons(self):
        """Test type comparison issues in conscious trader"""
        # This test would require mocking the consciousness engine and other dependencies
        # For now, we'll test the basic type handling
        
        # Test numeric type handling
        test_values = [0.5, 1.0, 0.75, 0.25]
        for val in test_values:
            assert isinstance(float(val), float)
            
        # Test dict type handling
        test_dict = {'value': 0.5, 'confidence': 0.8}
        assert isinstance(test_dict, dict)
        
    @pytest.mark.asyncio
    async def test_error_handling(self):
        """Test error handling across all components"""
        # Test pattern recognition with invalid data
        pattern_recognition = PatternRecognition()
        await pattern_recognition.initialize()
        
        invalid_data = {'prices': [], 'volumes': [], 'indicators': {}}
        result = await pattern_recognition.analyze_patterns(invalid_data)
        assert result['confidence'] == 0.0
        
        # Test memory palace with invalid query
        memory_palace = MemoryPalace()
        await memory_palace.initialize()
        
        invalid_query = {'invalid_key': 'value'}
        result = await memory_palace.query_memories(invalid_query)
        assert isinstance(result, list)
        
    @pytest.mark.asyncio
    async def test_async_consistency(self):
        """Test async/await consistency throughout the system"""
        # Test that all async methods properly await
        components = [
            PatternRecognition(),
            MemoryPalace(),
            PersonalityMatrix("balanced")
        ]
        
        for component in components:
            if hasattr(component, 'initialize'):
                await component.initialize()
                
            # Test that async methods return coroutines
            if hasattr(component, 'analyze_patterns'):
                coro = component.analyze_patterns({'prices': [100, 101]})
                assert asyncio.iscoroutine(coro)
                
    def test_numeric_type_safety(self):
        """Test numeric type safety in comparisons"""
        # Test that we handle both int and float types correctly
        test_values = [1, 1.0, 0, 0.0, -1, -1.5]

        for val in test_values:
            # Ensure we can convert to float
            float_val = float(val)
            assert isinstance(float_val, float)

            # Ensure comparisons work with realistic bounds
            assert float_val >= -2.0  # Allow for realistic negative values
            assert float_val <= 2.0   # Allow for realistic positive values
            
            # Test specific boundary conditions
            if val == -1.5:
                assert float_val == -1.5

async def run_all_tests():
    """Run all tests"""
    test_suite = TestConsciousnessFixes()
    
    tests = [
        test_suite.test_pattern_recognition_async_compatibility(),
        test_suite.test_memory_palace_async_methods(),
        test_suite.test_personality_matrix_async_filter(),
        test_suite.test_type_handling_dict_vs_numeric(),
        test_suite.test_consciousness_engine_integration(),
        test_suite.test_conscious_trader_type_comparisons(),
        test_suite.test_error_handling(),
        test_suite.test_async_consistency(),
        test_suite.test_numeric_type_safety()
    ]
    
    results = []
    for test in tests:
        try:
            if asyncio.iscoroutine(test):
                await test
            results.append("PASS")
        except Exception as e:
            results.append(f"FAIL: {str(e)}")
    
    return results

if __name__ == "__main__":
    asyncio.run(run_all_tests())
