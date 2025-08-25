"""
Gas Optimization Module for Flash Loan Arbitrage
Implements dynamic gas pricing, MEV protection, and transaction optimization
"""

import asyncio
import logging
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
from dataclasses import dataclass
from decimal import Decimal
import json
import aiohttp
from web3 import Web3
from eth_account import Account
from eth_account.messages import encode_defunct
import time

logger = logging.getLogger(__name__)

@dataclass
class GasStrategy:
    """Gas pricing strategy"""
    name: str
    max_fee_per_gas: int  # in gwei
    max_priority_fee_per_gas: int  # in gwei
    confidence_threshold: float
    use_flashbots: bool
    
@dataclass
class GasEstimate:
    """Gas estimation result"""
    gas_limit: int
    base_fee: int
    priority_fee: int
    max_fee: int
    estimated_cost_eth: float
    estimated_cost_usd: float
    strategy: str
    includes_mev_protection: bool

class GasOptimizer:
    """
    Advanced gas optimization for flash loan arbitrage
    Features:
    - Dynamic gas pricing based on network conditions
    - MEV protection via Flashbots
    - Gas estimation with safety buffers
    - Transaction bundling for efficiency
    """
    
    def __init__(self, web3_provider: Optional[str] = None):
        # Web3 setup
        self.w3 = Web3(Web3.HTTPProvider(web3_provider or "https://eth-mainnet.g.alchemy.com/v2/demo"))
        
        # Gas strategies
        self.strategies = {
            'slow': GasStrategy(
                name='slow',
                max_fee_per_gas=20,
                max_priority_fee_per_gas=1,
                confidence_threshold=0.5,
                use_flashbots=False
            ),
            'standard': GasStrategy(
                name='standard',
                max_fee_per_gas=40,
                max_priority_fee_per_gas=2,
                confidence_threshold=0.7,
                use_flashbots=False
            ),
            'fast': GasStrategy(
                name='fast',
                max_fee_per_gas=60,
                max_priority_fee_per_gas=5,
                confidence_threshold=0.85,
                use_flashbots=True
            ),
            'instant': GasStrategy(
                name='instant',
                max_fee_per_gas=100,
                max_priority_fee_per_gas=10,
                confidence_threshold=0.95,
                use_flashbots=True
            ),
            'mev_protected': GasStrategy(
                name='mev_protected',
                max_fee_per_gas=80,
                max_priority_fee_per_gas=8,
                confidence_threshold=0.9,
                use_flashbots=True
            )
        }
        
        # Flashbots configuration - Updated with correct endpoints
        self.flashbots_endpoints = {
            'mainnet': 'https://rpc.flashbots.net',  # Correct Flashbots RPC endpoint
            'goerli': 'https://relay-goerli.flashbots.net',
            'sepolia': 'https://relay-sepolia.flashbots.net'
        }
        
        # Alternative MEV protection services (no signup required)
        self.mev_protection_alternatives = {
            'standard': None,  # Standard mempool (no MEV protection)
            'private': 'https://rpc.flashbots.net',  # Flashbots private mempool
            'eden': 'https://api.edennetwork.io/v1/rpc',  # Eden Network (optional)
        }
        
        self.current_network = 'mainnet'
        self.flashbots_relay = self.flashbots_endpoints['mainnet']
        self.flashbots_enabled = True
        self.flashbots_signer = None  # Will be set if private key provided
        self.use_mev_protection = True  # Enable MEV protection by default
        
        # Gas tracking
        self.gas_history = []
        self.current_base_fee = 0
        self.gas_price_cache = {}
        self.cache_duration = 10  # seconds
        
        # MEV protection settings
        self.mev_protection_threshold = 10000  # $10k USD
        self.bundle_timeout = 25  # seconds
        
        # Network stats
        self.eth_price = 2000  # Default, will be updated
        self.block_time = 12  # seconds
        
    async def initialize(self, flashbots_key: Optional[str] = None):
        """Initialize gas optimizer"""
        logger.info("⛽ Initializing Gas Optimizer...")
        
        # Set up Flashbots signer if key provided
        if flashbots_key:
            self.flashbots_signer = Account.from_key(flashbots_key)
            logger.info("✅ Flashbots signer configured")
        
        # Start monitoring tasks
        asyncio.create_task(self._monitor_gas_prices())
        asyncio.create_task(self._update_eth_price())
        
        # Get initial gas price
        await self._update_gas_prices()
        
        logger.info("✅ Gas Optimizer initialized")
        return self
    
    async def optimize_transaction(
        self,
        tx_params: Dict[str, Any],
        opportunity_value: float,
        urgency: str = 'standard'
    ) -> Dict[str, Any]:
        """
        Optimize transaction parameters for best execution
        
        Args:
            tx_params: Transaction parameters
            opportunity_value: Value of arbitrage opportunity in USD
            urgency: Transaction urgency level
            
        Returns:
            Optimized transaction parameters
        """
        # Select strategy based on urgency and value
        strategy = self._select_strategy(opportunity_value, urgency)
        
        # Estimate gas
        gas_estimate = await self._estimate_gas_with_buffer(tx_params, strategy)
        
        # Determine if MEV protection needed
        use_mev_protection = self._needs_mev_protection(opportunity_value, strategy)
        
        # Build optimized transaction
        optimized_tx = {
            **tx_params,
            'gas': gas_estimate.gas_limit,
            'maxFeePerGas': Web3.to_wei(gas_estimate.max_fee, 'gwei'),
            'maxPriorityFeePerGas': Web3.to_wei(gas_estimate.priority_fee, 'gwei'),
            'type': 2,  # EIP-1559 transaction
        }
        
        # Add MEV protection if needed
        if use_mev_protection and self.flashbots_enabled:
            flashbots_bundle = await self._create_flashbots_bundle(optimized_tx)
            return {
                'transaction': optimized_tx,
                'flashbots_bundle': flashbots_bundle,
                'use_flashbots': True,
                'gas_estimate': gas_estimate,
                'strategy': strategy.name
            }
        
        return {
            'transaction': optimized_tx,
            'use_flashbots': False,
            'gas_estimate': gas_estimate,
            'strategy': strategy.name
        }
    
    async def calculate_optimal_gas_price(
        self,
        target_confirmation_time: int = 1  # blocks
    ) -> Dict[str, int]:
        """
        Calculate optimal gas price for target confirmation time
        
        Args:
            target_confirmation_time: Target blocks for confirmation
            
        Returns:
            Gas price recommendations
        """
        # Get current gas prices
        current_prices = await self._get_current_gas_prices()
        
        # Calculate recommendations based on target
        if target_confirmation_time <= 1:
            # Need immediate inclusion
            return {
                'maxFeePerGas': int(current_prices['fast'] * 1.2),
                'maxPriorityFeePerGas': int(current_prices['fast_priority'] * 1.2)
            }
        elif target_confirmation_time <= 3:
            # Fast inclusion
            return {
                'maxFeePerGas': current_prices['fast'],
                'maxPriorityFeePerGas': current_prices['fast_priority']
            }
        else:
            # Standard inclusion
            return {
                'maxFeePerGas': current_prices['standard'],
                'maxPriorityFeePerGas': current_prices['standard_priority']
            }
    
    async def estimate_transaction_cost(
        self,
        gas_limit: int,
        strategy: str = 'standard'
    ) -> GasEstimate:
        """
        Estimate transaction cost with current gas prices
        
        Args:
            gas_limit: Gas limit for transaction
            strategy: Gas strategy to use
            
        Returns:
            Gas estimate with costs
        """
        # Get strategy
        gas_strategy = self.strategies.get(strategy, self.strategies['standard'])
        
        # Get current prices
        current_prices = await self._get_current_gas_prices()
        base_fee = current_prices['base_fee']
        
        # Calculate fees
        priority_fee = min(gas_strategy.max_priority_fee_per_gas, current_prices['fast_priority'])
        max_fee = min(gas_strategy.max_fee_per_gas, base_fee + priority_fee)
        
        # Calculate costs
        max_cost_wei = gas_limit * max_fee * 1e9
        max_cost_eth = max_cost_wei / 1e18
        max_cost_usd = max_cost_eth * self.eth_price
        
        return GasEstimate(
            gas_limit=gas_limit,
            base_fee=base_fee,
            priority_fee=priority_fee,
            max_fee=max_fee,
            estimated_cost_eth=max_cost_eth,
            estimated_cost_usd=max_cost_usd,
            strategy=strategy,
            includes_mev_protection=gas_strategy.use_flashbots
        )
    
    async def create_flashbots_bundle(
        self,
        transactions: List[Dict],
        target_block: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Create Flashbots bundle for MEV protection
        
        Args:
            transactions: List of transactions to bundle
            target_block: Target block number
            
        Returns:
            Flashbots bundle
        """
        if not self.flashbots_signer:
            raise ValueError("Flashbots signer not configured")
        
        # Get target block if not specified
        if not target_block:
            current_block = await self.w3.eth.block_number
            target_block = current_block + 1
        
        # Build bundle
        bundle = {
            'txs': [],
            'blockNumber': hex(target_block),
            'minTimestamp': 0,
            'maxTimestamp': int(time.time()) + 120,
            'revertingTxHashes': []
        }
        
        # Add transactions to bundle
        for tx in transactions:
            # Sign transaction
            signed_tx = self.w3.eth.account.sign_transaction(tx, private_key=tx.get('private_key'))
            bundle['txs'].append(signed_tx.rawTransaction.hex())
        
        # Sign bundle
        bundle_hash = self._compute_bundle_hash(bundle)
        signature = self.flashbots_signer.signHash(bundle_hash)
        
        return {
            'bundle': bundle,
            'signature': signature.signature.hex(),
            'target_block': target_block,
            'bundle_hash': bundle_hash.hex()
        }
    
    async def submit_flashbots_bundle(
        self,
        bundle: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Submit bundle to Flashbots relay
        
        Args:
            bundle: Flashbots bundle
            
        Returns:
            Submission result
        """
        headers = {
            'Content-Type': 'application/json',
            'X-Flashbots-Signature': f"{self.flashbots_signer.address}:{bundle['signature']}"
        }
        
        payload = {
            'jsonrpc': '2.0',
            'method': 'eth_sendBundle',
            'params': [bundle['bundle']],
            'id': 1
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                self.flashbots_relay,
                headers=headers,
                json=payload
            ) as response:
                result = await response.json()
                
                if 'error' in result:
                    logger.error(f"Flashbots submission error: {result['error']}")
                    return {'success': False, 'error': result['error']}
                
                return {
                    'success': True,
                    'bundle_hash': bundle['bundle_hash'],
                    'target_block': bundle['target_block']
                }
    
    async def monitor_bundle_inclusion(
        self,
        bundle_hash: str,
        target_block: int,
        timeout: int = 25
    ) -> bool:
        """
        Monitor if Flashbots bundle was included
        
        Args:
            bundle_hash: Bundle hash
            target_block: Target block number
            timeout: Timeout in seconds
            
        Returns:
            True if bundle was included
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            current_block = await self.w3.eth.block_number
            
            if current_block > target_block:
                # Check if bundle was included
                block = await self.w3.eth.get_block(target_block, full_transactions=True)
                
                # Check transactions in block
                for tx in block.transactions:
                    # Would check if transaction is from our bundle
                    pass
                
                return False  # Bundle not included
            
            await asyncio.sleep(1)
        
        return False  # Timeout
    
    def _select_strategy(
        self,
        opportunity_value: float,
        urgency: str
    ) -> GasStrategy:
        """Select optimal gas strategy"""
        # High value opportunities need MEV protection
        if opportunity_value >= self.mev_protection_threshold:
            return self.strategies['mev_protected']
        
        # Select based on urgency
        if urgency == 'instant':
            return self.strategies['instant']
        elif urgency == 'fast':
            return self.strategies['fast']
        elif urgency == 'slow':
            return self.strategies['slow']
        else:
            return self.strategies['standard']
    
    def _needs_mev_protection(
        self,
        opportunity_value: float,
        strategy: GasStrategy
    ) -> bool:
        """Determine if MEV protection is needed"""
        return (
            opportunity_value >= self.mev_protection_threshold or
            strategy.use_flashbots
        )
    
    async def _estimate_gas_with_buffer(
        self,
        tx_params: Dict,
        strategy: GasStrategy
    ) -> GasEstimate:
        """Estimate gas with safety buffer"""
        try:
            # Base estimation
            base_estimate = 400000  # Base for flash loan arbitrage
            
            # Add buffer based on strategy
            if strategy.name == 'instant':
                buffer = 1.3  # 30% buffer
            elif strategy.name == 'fast':
                buffer = 1.2  # 20% buffer
            else:
                buffer = 1.15  # 15% buffer
            
            gas_limit = int(base_estimate * buffer)
            
            # Get cost estimate
            return await self.estimate_transaction_cost(gas_limit, strategy.name)
            
        except Exception as e:
            logger.error(f"Gas estimation error: {e}")
            # Return conservative estimate
            return await self.estimate_transaction_cost(500000, strategy.name)
    
    async def _get_current_gas_prices(self) -> Dict[str, int]:
        """Get current gas prices from network"""
        # Check cache
        cache_key = 'gas_prices'
        if cache_key in self.gas_price_cache:
            cached_time, cached_prices = self.gas_price_cache[cache_key]
            if time.time() - cached_time < self.cache_duration:
                return cached_prices
        
        try:
            # Get latest block for base fee
            latest_block = await self.w3.eth.get_block('latest')
            base_fee = latest_block.get('baseFeePerGas', 0) // 1e9  # Convert to gwei
            
            # Get gas price
            gas_price = await self.w3.eth.gas_price
            gas_price_gwei = gas_price // 1e9
            
            # Calculate different priority levels
            prices = {
                'base_fee': base_fee,
                'slow': base_fee + 1,
                'slow_priority': 1,
                'standard': base_fee + 2,
                'standard_priority': 2,
                'fast': base_fee + 5,
                'fast_priority': 5,
                'instant': base_fee + 10,
                'instant_priority': 10
            }
            
            # Cache prices
            self.gas_price_cache[cache_key] = (time.time(), prices)
            
            return prices
            
        except Exception as e:
            logger.error(f"Error getting gas prices: {e}")
            # Return default prices
            return {
                'base_fee': 30,
                'slow': 31,
                'slow_priority': 1,
                'standard': 32,
                'standard_priority': 2,
                'fast': 35,
                'fast_priority': 5,
                'instant': 40,
                'instant_priority': 10
            }
    
    async def _update_gas_prices(self):
        """Update gas price data"""
        prices = await self._get_current_gas_prices()
        self.current_base_fee = prices['base_fee']
        
        # Store in history
        self.gas_history.append({
            'timestamp': datetime.now(),
            'base_fee': prices['base_fee'],
            'fast': prices['fast'],
            'standard': prices['standard']
        })
        
        # Keep only last hour of history
        cutoff = datetime.now() - timedelta(hours=1)
        self.gas_history = [
            entry for entry in self.gas_history 
            if entry['timestamp'] > cutoff
        ]
    
    async def _monitor_gas_prices(self):
        """Monitor gas prices continuously"""
        while True:
            try:
                await self._update_gas_prices()
                await asyncio.sleep(10)  # Update every 10 seconds
            except Exception as e:
                logger.error(f"Gas monitoring error: {e}")
                await asyncio.sleep(30)
    
    async def _update_eth_price(self):
        """Update ETH price for cost calculations"""
        while True:
            try:
                # In production, would fetch from price oracle
                # For now, using mock price
                self.eth_price = 2000 + (time.time() % 100)  # Mock fluctuation
                await asyncio.sleep(60)  # Update every minute
            except Exception as e:
                logger.error(f"ETH price update error: {e}")
                await asyncio.sleep(300)
    
    async def _create_flashbots_bundle(
        self,
        transaction: Dict
    ) -> Dict[str, Any]:
        """Create Flashbots bundle for single transaction"""
        return await self.create_flashbots_bundle([transaction])
    
    def _compute_bundle_hash(self, bundle: Dict) -> bytes:
        """Compute bundle hash for signing"""
        # Simplified hash computation
        bundle_str = json.dumps(bundle, sort_keys=True)
        return Web3.keccak(text=bundle_str)
    
    def get_gas_statistics(self) -> Dict[str, Any]:
        """Get gas usage statistics"""
        if not self.gas_history:
            return {
                'average_base_fee': 0,
                'min_base_fee': 0,
                'max_base_fee': 0,
                'current_base_fee': self.current_base_fee,
                'trend': 'stable'
            }
        
        base_fees = [entry['base_fee'] for entry in self.gas_history]
        
        # Calculate trend
        if len(base_fees) >= 2:
            recent_avg = sum(base_fees[-5:]) / min(5, len(base_fees))
            older_avg = sum(base_fees[:-5]) / max(1, len(base_fees) - 5)
            
            if recent_avg > older_avg * 1.1:
                trend = 'increasing'
            elif recent_avg < older_avg * 0.9:
                trend = 'decreasing'
            else:
                trend = 'stable'
        else:
            trend = 'stable'
        
        return {
            'average_base_fee': sum(base_fees) / len(base_fees),
            'min_base_fee': min(base_fees),
            'max_base_fee': max(base_fees),
            'current_base_fee': self.current_base_fee,
            'trend': trend,
            'samples': len(base_fees)
        }
    
    async def recommend_execution_time(
        self,
        opportunity_value: float
    ) -> Dict[str, Any]:
        """
        Recommend optimal execution time based on gas prices
        
        Args:
            opportunity_value: Value of opportunity in USD
            
        Returns:
            Execution recommendation
        """
        stats = self.get_gas_statistics()
        
        # If gas is trending down, might wait
        if stats['trend'] == 'decreasing' and opportunity_value < 1000:
            return {
                'recommendation': 'wait',
                'reason': 'Gas prices decreasing',
                'wait_time': 60,  # seconds
                'confidence': 0.7
            }
        
        # If gas is high but opportunity is valuable, execute now
        if stats['current_base_fee'] > 50 and opportunity_value > 5000:
            return {
                'recommendation': 'execute_now',
                'reason': 'High value opportunity',
                'strategy': 'mev_protected',
                'confidence': 0.9
            }
        
        # Standard recommendation
        return {
            'recommendation': 'execute_now',
            'reason': 'Normal conditions',
            'strategy': 'standard',
            'confidence': 0.8
        }
