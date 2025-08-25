"""
Test Suite for Flash Loan Arbitrage System
Tests all components of the flash loan implementation
"""

import asyncio
import pytest
import json
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime, timedelta
from decimal import Decimal

from .flash_loan_executor_v2 import FlashLoanExecutorV2, FlashLoanConfig, ArbitrageParams
from .gas_optimizer import GasOptimizer, GasStrategy, GasEstimate
from .flash_loan_monitor import FlashLoanMonitor, ArbitrageOpportunity

# Test configuration
TEST_CONFIG = FlashLoanConfig(
    contract_address='0x0000000000000000000000000000000000000000',
    contract_abi=[],
    private_key='0x' + '0' * 64,
    web3_provider='http://localhost:8545',
    min_profit_usd=50.0,
    max_gas_price_gwei=100
)

class TestFlashLoanExecutor:
    """Test Flash Loan Executor"""
    
    @pytest.fixture
    async def executor(self):
        """Create test executor"""
        executor = FlashLoanExecutorV2(TEST_CONFIG)
        # Mock Web3 connection
        executor.w3.is_connected = Mock(return_value=True)
        return executor
    
    @pytest.mark.asyncio
    async def test_initialization(self, executor):
        """Test executor initialization"""
        # Mock gas optimizer initialization
        executor.gas_optimizer.initialize = AsyncMock(return_value=executor.gas_optimizer)
        
        result = await executor.initialize()
        assert result == executor
        assert executor.gas_optimizer.initialize.called
    
    @pytest.mark.asyncio
    async def test_build_arbitrage_params(self, executor):
        """Test building arbitrage parameters"""
        opportunity = {
            'token_a': 'USDC',
            'token_b': 'USDT',
            'dex_a': 'uniswap_v2',
            'dex_b': 'sushiswap',
            'amount': 10000,
            'flash_provider': 'aave_v3'
        }
        
        # Mock swap calldata building
        executor._build_swap_calldata = AsyncMock(return_value=b'0x1234')
        
        params = await executor._build_arbitrage_params(opportunity)
        
        assert params.token_a == executor.tokens['USDC']
        assert params.token_b == executor.tokens['USDT']
        assert params.dex_a == executor.dex_routers['uniswap_v2']
        assert params.dex_b == executor.dex_routers['sushiswap']
        assert params.amount_in == 10000 * 1e6  # USDC has 6 decimals
        assert params.flash_provider == 'aave_v3'
    
    @pytest.mark.asyncio
    async def test_simulate_arbitrage_profitable(self, executor):
        """Test profitable arbitrage simulation"""
        params = ArbitrageParams(
            token_a='0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
            token_b='0xdAC17F958D2ee523a2206206994597C13D831ec7',
            dex_a='0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D',
            dex_b='0xd9e1cE17f2641f24aE83637ab66a2cca9C378B9F',
            amount_in=10000000000,  # 10k USDC
            min_profit_bps=50,
            dex_a_calldata=b'',
            dex_b_calldata=b'',
            flash_provider='aave_v3'
        )
        
        result = await executor._simulate_arbitrage(params)
        
        assert 'profitable' in result
        assert 'expected_profit' in result
        assert 'gas_estimate' in result
    
    @pytest.mark.asyncio
    async def test_execute_flash_arbitrage(self, executor):
        """Test flash arbitrage execution"""
        opportunity = {
            'token_a': 'USDC',
            'token_b': 'USDT',
            'dex_a': 'uniswap_v2',
            'dex_b': 'sushiswap',
            'amount': 10000,
            'expected_profit_usd': 100,
            'flash_provider': 'aave_v3'
        }
        
        # Mock methods
        executor._build_arbitrage_params = AsyncMock()
        executor._simulate_arbitrage = AsyncMock(return_value={
            'profitable': True,
            'expected_profit': 100
        })
        executor._build_transaction = AsyncMock(return_value={'to': '0x123'})
        executor.gas_optimizer.optimize_transaction = AsyncMock(return_value={
            'transaction': {'to': '0x123'},
            'use_flashbots': False,
            'strategy': 'standard',
            'gas_estimate': Mock(gas_limit=400000)
        })
        executor._execute_standard = AsyncMock(return_value={
            'success': True,
            'tx_hash': '0xabc',
            'gas_used': 350000
        })
        
        result = await executor.execute_flash_arbitrage(opportunity)
        
        assert result['success'] == True
        assert result['tx_hash'] == '0xabc'
        assert result['profit_usd'] == 100
        assert result['strategy'] == 'standard'
    
    @pytest.mark.asyncio
    async def test_get_flash_loan_liquidity(self, executor):
        """Test getting flash loan liquidity"""
        # Mock contract call
        with patch.object(executor.w3.eth, 'contract') as mock_contract:
            mock_pool = Mock()
            mock_pool.functions.getReserveData.return_value.call.return_value = [
                10000000 * 10**18,  # totalAToken
                0, 0, 0, 0, 0, 0, 0, 0, 0
            ]
            mock_contract.return_value = mock_pool
            
            result = await executor.get_flash_loan_liquidity('USDC', 'aave_v3')
            
            assert result['provider'] == 'aave_v3'
            assert result['token'] == 'USDC'
            assert result['available_liquidity'] > 0
            assert result['fee_bps'] == 5


class TestGasOptimizer:
    """Test Gas Optimizer"""
    
    @pytest.fixture
    async def optimizer(self):
        """Create test optimizer"""
        optimizer = GasOptimizer()
        return optimizer
    
    @pytest.mark.asyncio
    async def test_initialization(self, optimizer):
        """Test optimizer initialization"""
        result = await optimizer.initialize()
        assert result == optimizer
    
    @pytest.mark.asyncio
    async def test_optimize_transaction(self, optimizer):
        """Test transaction optimization"""
        tx_params = {
            'to': '0x123',
            'value': 0,
            'data': '0x'
        }
        
        # Mock gas estimation
        optimizer._estimate_gas_with_buffer = AsyncMock(return_value=GasEstimate(
            gas_limit=400000,
            base_fee=30,
            priority_fee=2,
            max_fee=32,
            estimated_cost_eth=0.0128,
            estimated_cost_usd=25.6,
            strategy='standard',
            includes_mev_protection=False
        ))
        
        result = await optimizer.optimize_transaction(tx_params, 100, 'standard')
        
        assert 'transaction' in result
        assert 'gas_estimate' in result
        assert result['strategy'] == 'standard'
        assert result['transaction']['gas'] == 400000
    
    @pytest.mark.asyncio
    async def test_calculate_optimal_gas_price(self, optimizer):
        """Test optimal gas price calculation"""
        # Mock current gas prices
        optimizer._get_current_gas_prices = AsyncMock(return_value={
            'base_fee': 30,
            'fast': 35,
            'fast_priority': 5,
            'standard': 32,
            'standard_priority': 2
        })
        
        # Test immediate confirmation
        result = await optimizer.calculate_optimal_gas_price(1)
        assert result['maxFeePerGas'] > 35
        
        # Test standard confirmation
        result = await optimizer.calculate_optimal_gas_price(5)
        assert result['maxFeePerGas'] == 32
    
    @pytest.mark.asyncio
    async def test_estimate_transaction_cost(self, optimizer):
        """Test transaction cost estimation"""
        # Mock current prices
        optimizer._get_current_gas_prices = AsyncMock(return_value={
            'base_fee': 30,
            'fast_priority': 5
        })
        optimizer.eth_price = 2000
        
        estimate = await optimizer.estimate_transaction_cost(400000, 'standard')
        
        assert estimate.gas_limit == 400000
        assert estimate.estimated_cost_usd > 0
        assert estimate.strategy == 'standard'
    
    def test_select_strategy(self, optimizer):
        """Test strategy selection"""
        # High value needs MEV protection
        strategy = optimizer._select_strategy(15000, 'standard')
        assert strategy.name == 'mev_protected'
        
        # Low value standard
        strategy = optimizer._select_strategy(100, 'standard')
        assert strategy.name == 'standard'
        
        # Instant urgency
        strategy = optimizer._select_strategy(100, 'instant')
        assert strategy.name == 'instant'
    
    def test_needs_mev_protection(self, optimizer):
        """Test MEV protection determination"""
        strategy = optimizer.strategies['mev_protected']
        
        # High value needs protection
        assert optimizer._needs_mev_protection(15000, strategy) == True
        
        # Low value with non-MEV strategy
        assert optimizer._needs_mev_protection(100, optimizer.strategies['standard']) == False


class TestFlashLoanMonitor:
    """Test Flash Loan Monitor"""
    
    @pytest.fixture
    async def monitor(self):
        """Create test monitor"""
        monitor = FlashLoanMonitor()
        return monitor
    
    @pytest.mark.asyncio
    async def test_create_opportunity(self, monitor):
        """Test opportunity creation"""
        opp = monitor._create_opportunity(
            'WETH', 'USDC',
            'uniswap_v2', 'sushiswap',
            2000, 2010,
            5000000, 5000000
        )
        
        assert opp is not None
        assert opp.token_a == 'WETH'
        assert opp.token_b == 'USDC'
        assert opp.price_diff_pct == 0.5
        assert opp.estimated_profit_usd > 0
    
    def test_calculate_confidence(self, monitor):
        """Test confidence calculation"""
        # High price diff, high liquidity
        confidence = monitor._calculate_confidence(2.0, 5000000, 10000000, 10000000)
        assert confidence > 0.8
        
        # Low price diff, low liquidity
        confidence = monitor._calculate_confidence(0.3, 50000, 100000, 100000)
        assert confidence < 0.5
    
    def test_select_flash_provider(self, monitor):
        """Test flash provider selection"""
        # Small USDC amount - use Balancer (no fee)
        provider = monitor._select_flash_provider('USDC', 100000)
        assert provider == 'balancer'
        
        # Large USDC amount - use Aave (better liquidity)
        provider = monitor._select_flash_provider('USDC', 5000000)
        assert provider == 'aave_v3'
        
        # Other token - use Aave
        provider = monitor._select_flash_provider('LINK', 100000)
        assert provider == 'aave_v3'
    
    def test_filter_opportunities(self, monitor):
        """Test opportunity filtering"""
        opportunities = [
            ArbitrageOpportunity(
                id='1',
                token_a='WETH',
                token_b='USDC',
                dex_buy='uniswap_v2',
                dex_sell='sushiswap',
                price_buy=2000,
                price_sell=2010,
                price_diff_pct=0.5,
                estimated_profit_usd=100,
                liquidity_available=1000000,
                confidence_score=0.8,
                flash_provider='aave_v3',
                timestamp=datetime.now(),
                expires_at=datetime.now() + timedelta(seconds=30)
            ),
            ArbitrageOpportunity(
                id='2',
                token_a='WETH',
                token_b='USDT',
                dex_buy='curve',
                dex_sell='balancer',
                price_buy=2000,
                price_sell=2002,
                price_diff_pct=0.1,
                estimated_profit_usd=20,  # Below threshold
                liquidity_available=500000,
                confidence_score=0.4,  # Low confidence
                flash_provider='aave_v3',
                timestamp=datetime.now(),
                expires_at=datetime.now() + timedelta(seconds=30)
            )
        ]
        
        filtered = monitor._filter_opportunities(opportunities)
        assert len(filtered) == 1
        assert filtered[0].id == '1'
    
    def test_rank_opportunities(self, monitor):
        """Test opportunity ranking"""
        opportunities = [
            Mock(estimated_profit_usd=100, confidence_score=0.8),
            Mock(estimated_profit_usd=200, confidence_score=0.6),
            Mock(estimated_profit_usd=50, confidence_score=0.9)
        ]
        
        ranked = monitor._rank_opportunities(opportunities)
        
        # Should be ranked by profit * confidence
        assert ranked[0].estimated_profit_usd == 200  # 200 * 0.6 = 120
        assert ranked[1].estimated_profit_usd == 100  # 100 * 0.8 = 80
        assert ranked[2].estimated_profit_usd == 50   # 50 * 0.9 = 45


# Integration tests
class TestIntegration:
    """Integration tests for the flash loan system"""
    
    @pytest.mark.asyncio
    async def test_full_arbitrage_flow(self):
        """Test complete arbitrage flow from monitoring to execution"""
        # Create components
        monitor = FlashLoanMonitor()
        executor = FlashLoanExecutorV2(TEST_CONFIG)
        optimizer = GasOptimizer()
        
        # Mock connections
        executor.w3.is_connected = Mock(return_value=True)
        
        # Create mock opportunity
        opportunity = {
            'token_a': 'USDC',
            'token_b': 'USDT',
            'dex_a': 'uniswap_v2',
            'dex_b': 'sushiswap',
            'amount': 10000,
            'expected_profit_usd': 100,
            'price_buy': 0.999,
            'price_sell': 1.001,
            'flash_provider': 'aave_v3'
        }
        
        # Mock monitor finding opportunity
        monitor.opportunities = [
            ArbitrageOpportunity(
                id='test_1',
                token_a='USDC',
                token_b='USDT',
                dex_buy='uniswap_v2',
                dex_sell='sushiswap',
                price_buy=0.999,
                price_sell=1.001,
                price_diff_pct=0.2,
                estimated_profit_usd=100,
                liquidity_available=1000000,
                confidence_score=0.8,
                flash_provider='aave_v3',
                timestamp=datetime.now(),
                expires_at=datetime.now() + timedelta(seconds=30)
            )
        ]
        
        # Get opportunities
        opps = monitor.get_opportunities()
        assert len(opps) > 0
        
        # Mock execution
        executor._build_arbitrage_params = AsyncMock()
        executor._simulate_arbitrage = AsyncMock(return_value={
            'profitable': True,
            'expected_profit': 100
        })
        executor._build_transaction = AsyncMock(return_value={'to': '0x123'})
        executor.gas_optimizer = optimizer
        optimizer._estimate_gas_with_buffer = AsyncMock(return_value=GasEstimate(
            gas_limit=400000,
            base_fee=30,
            priority_fee=2,
            max_fee=32,
            estimated_cost_eth=0.0128,
            estimated_cost_usd=25.6,
            strategy='standard',
            includes_mev_protection=False
        ))
        executor._execute_standard = AsyncMock(return_value={
            'success': True,
            'tx_hash': '0xabc123',
            'gas_used': 350000
        })
        
        # Execute arbitrage
        result = await executor.execute_flash_arbitrage(opportunity)
        
        assert result['success'] == True
        assert result['tx_hash'] == '0xabc123'
        assert result['profit_usd'] == 100


def run_tests():
    """Run all tests"""
    pytest.main([__file__, '-v'])


if __name__ == '__main__':
    run_tests()
