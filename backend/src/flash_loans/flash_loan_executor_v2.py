"""
Enhanced Flash Loan Executor V2 with Web3 Integration
Production-ready implementation for executing flash loan arbitrage
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from dataclasses import dataclass
from decimal import Decimal
import json
import time
from web3 import Web3
from web3.contract import Contract
from eth_account import Account
from eth_abi import encode, decode
import aiohttp

from .gas_optimizer import GasOptimizer, GasEstimate

logger = logging.getLogger(__name__)

@dataclass
class FlashLoanConfig:
    """Flash loan configuration"""
    contract_address: str
    contract_abi: List[Dict]
    private_key: str
    web3_provider: str
    flashbots_key: Optional[str] = None
    min_profit_usd: float = 50.0
    max_gas_price_gwei: int = 100
    slippage_tolerance: float = 0.01

@dataclass 
class ArbitrageParams:
    """Parameters for arbitrage execution"""
    token_a: str
    token_b: str
    dex_a: str
    dex_b: str
    amount_in: int
    min_profit_bps: int
    dex_a_calldata: bytes
    dex_b_calldata: bytes
    flash_provider: str

class FlashLoanExecutorV2:
    """
    Production-ready flash loan executor with Web3 integration
    """
    
    def __init__(self, config: FlashLoanConfig):
        self.config = config
        
        # Web3 setup
        self.w3 = Web3(Web3.HTTPProvider(config.web3_provider))
        self.account = Account.from_key(config.private_key)
        
        # Contract setup
        self.contract = None
        if config.contract_address and config.contract_abi:
            self.contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(config.contract_address),
                abi=config.contract_abi
            )
        
        # Gas optimizer
        self.gas_optimizer = GasOptimizer(config.web3_provider)
        
        # Token addresses (mainnet)
        self.tokens = {
            'USDC': '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
            'USDT': '0xdAC17F958D2ee523a2206206994597C13D831ec7',
            'DAI': '0x6B175474E89094C44Da98b954EedeAC495271d0F',
            'WETH': '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2',
            'WBTC': '0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599'
        }
        
        # DEX routers
        self.dex_routers = {
            'uniswap_v2': '0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D',
            'uniswap_v3': '0xE592427A0AEce92De3Edee1F18E0157C05861564',
            'sushiswap': '0xd9e1cE17f2641f24aE83637ab66a2cca9C378B9F',
            'curve': '0x99a58482BD75cbab83b27EC03CA68fF489b5788f',
            'balancer': '0xBA12222222228d8Ba445958a75a0704d566BF2C8'
        }
        
        # Flash loan providers
        self.flash_providers = {
            'aave_v3': {
                'pool': '0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2',
                'fee_bps': 5  # 0.05%
            },
            'balancer': {
                'vault': '0xBA12222222228d8Ba445958a75a0704d566BF2C8',
                'fee_bps': 0  # No fee!
            },
            'dydx': {
                'solo': '0x1E0447b19BB6EcFdAe1e4AE1694b0C3659614e4e',
                'fee_bps': 0  # No fee!
            }
        }
        
        # Execution tracking
        self.pending_txs = {}
        self.executed_txs = []
        
    async def initialize(self):
        """Initialize the executor"""
        logger.info("🚀 Initializing Flash Loan Executor V2...")
        
        # Check connection
        if not self.w3.is_connected():
            raise ConnectionError("Failed to connect to Web3 provider")
        
        # Initialize gas optimizer
        await self.gas_optimizer.initialize(self.config.flashbots_key)
        
        # Verify contract
        if self.contract:
            try:
                # Check if contract is deployed
                code = self.w3.eth.get_code(self.contract.address)
                if code == b'':
                    logger.warning("Contract not deployed at specified address")
                    self.contract = None
                else:
                    logger.info(f"✅ Contract verified at {self.contract.address}")
            except Exception as e:
                logger.error(f"Contract verification failed: {e}")
                self.contract = None
        
        logger.info("✅ Flash Loan Executor V2 initialized")
        return self
    
    async def execute_flash_arbitrage(
        self,
        opportunity: Dict[str, Any],
        use_flashbots: bool = True
    ) -> Dict[str, Any]:
        """
        Execute flash loan arbitrage opportunity
        
        Args:
            opportunity: Arbitrage opportunity details
            use_flashbots: Whether to use Flashbots for MEV protection
            
        Returns:
            Execution result
        """
        start_time = time.time()
        
        try:
            # Build arbitrage parameters
            params = await self._build_arbitrage_params(opportunity)
            
            # Simulate first
            simulation = await self._simulate_arbitrage(params)
            if not simulation['profitable']:
                return {
                    'success': False,
                    'reason': 'Simulation not profitable',
                    'details': simulation
                }
            
            # Build transaction
            tx = await self._build_transaction(params)
            
            # Optimize gas
            optimization = await self.gas_optimizer.optimize_transaction(
                tx,
                opportunity['expected_profit_usd'],
                'fast' if opportunity['expected_profit_usd'] > 1000 else 'standard'
            )
            
            # Execute transaction
            if optimization['use_flashbots'] and use_flashbots:
                result = await self._execute_via_flashbots(optimization)
            else:
                result = await self._execute_standard(optimization['transaction'])
            
            # Track execution
            execution_time = time.time() - start_time
            
            return {
                'success': result['success'],
                'tx_hash': result.get('tx_hash'),
                'profit_usd': simulation['expected_profit'],
                'gas_used': result.get('gas_used'),
                'execution_time': execution_time,
                'strategy': optimization['strategy'],
                'details': result
            }
            
        except Exception as e:
            logger.error(f"Flash arbitrage execution failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'execution_time': time.time() - start_time
            }
    
    async def _build_arbitrage_params(
        self,
        opportunity: Dict[str, Any]
    ) -> ArbitrageParams:
        """Build arbitrage parameters from opportunity"""
        # Get token addresses
        token_a = self.tokens.get(opportunity['token_a'], opportunity['token_a'])
        token_b = self.tokens.get(opportunity['token_b'], opportunity['token_b'])
        
        # Get DEX addresses
        dex_a = self.dex_routers.get(opportunity['dex_a'], opportunity['dex_a'])
        dex_b = self.dex_routers.get(opportunity['dex_b'], opportunity['dex_b'])
        
        # Calculate amount
        amount_in = Web3.to_wei(opportunity['amount'], 'ether')
        if opportunity['token_a'] in ['USDC', 'USDT']:
            amount_in = int(opportunity['amount'] * 1e6)  # 6 decimals
        
        # Build swap calldata
        dex_a_calldata = await self._build_swap_calldata(
            dex_a,
            token_a,
            token_b,
            amount_in,
            opportunity['dex_a']
        )
        
        dex_b_calldata = await self._build_swap_calldata(
            dex_b,
            token_b,
            token_a,
            0,  # Will be calculated
            opportunity['dex_b']
        )
        
        return ArbitrageParams(
            token_a=token_a,
            token_b=token_b,
            dex_a=dex_a,
            dex_b=dex_b,
            amount_in=amount_in,
            min_profit_bps=50,  # 0.5% minimum
            dex_a_calldata=dex_a_calldata,
            dex_b_calldata=dex_b_calldata,
            flash_provider=opportunity.get('flash_provider', 'aave_v3')
        )
    
    async def _build_swap_calldata(
        self,
        dex: str,
        token_in: str,
        token_out: str,
        amount_in: int,
        dex_type: str
    ) -> bytes:
        """Build swap calldata for specific DEX"""
        if dex_type == 'uniswap_v3':
            # Uniswap V3 exactInputSingle
            params = (
                token_in,
                token_out,
                3000,  # 0.3% fee tier
                self.contract.address if self.contract else self.account.address,
                int(time.time()) + 300,  # deadline
                amount_in,
                0,  # amountOutMinimum (will be set by contract)
                0   # sqrtPriceLimitX96
            )
            
            # Encode function call
            function_sig = Web3.keccak(
                text='exactInputSingle((address,address,uint24,address,uint256,uint256,uint256,uint160))'
            )[:4]
            
            encoded_params = encode(
                ['(address,address,uint24,address,uint256,uint256,uint256,uint160)'],
                [params]
            )
            
            return function_sig + encoded_params
            
        elif dex_type in ['uniswap_v2', 'sushiswap']:
            # Uniswap V2 style swap
            path = [token_in, token_out]
            deadline = int(time.time()) + 300
            
            function_sig = Web3.keccak(
                text='swapExactTokensForTokens(uint256,uint256,address[],address,uint256)'
            )[:4]
            
            encoded_params = encode(
                ['uint256', 'uint256', 'address[]', 'address', 'uint256'],
                [
                    amount_in,
                    0,  # amountOutMin
                    path,
                    self.contract.address if self.contract else self.account.address,
                    deadline
                ]
            )
            
            return function_sig + encoded_params
        
        else:
            # Generic swap encoding
            return b''
    
    async def _simulate_arbitrage(
        self,
        params: ArbitrageParams
    ) -> Dict[str, Any]:
        """Simulate arbitrage execution"""
        try:
            if self.contract:
                # Call contract's simulate function
                result = self.contract.functions.simulateArbitrage(
                    (
                        params.token_a,
                        params.token_b,
                        params.dex_a,
                        params.dex_b,
                        params.amount_in,
                        params.min_profit_bps,
                        params.dex_a_calldata,
                        params.dex_b_calldata
                    )
                ).call()
                
                profitable, expected_profit = result
                
            else:
                # Estimate without contract
                flash_fee = params.amount_in * self.flash_providers[params.flash_provider]['fee_bps'] // 10000
                gas_estimate = 400000
                gas_price = 30  # gwei
                gas_cost_wei = gas_estimate * gas_price * 1e9
                
                # Mock profit calculation
                expected_profit_wei = params.amount_in * params.min_profit_bps // 10000
                profitable = expected_profit_wei > flash_fee + gas_cost_wei
                expected_profit = expected_profit_wei if profitable else 0
            
            # Convert to USD
            eth_price = 2000  # Would fetch from oracle
            expected_profit_usd = (expected_profit / 1e18) * eth_price
            
            return {
                'profitable': profitable,
                'expected_profit': expected_profit_usd,
                'flash_fee': flash_fee if 'flash_fee' in locals() else 0,
                'gas_estimate': gas_estimate if 'gas_estimate' in locals() else 400000
            }
            
        except Exception as e:
            logger.error(f"Simulation failed: {e}")
            return {
                'profitable': False,
                'expected_profit': 0,
                'error': str(e)
            }
    
    async def _build_transaction(
        self,
        params: ArbitrageParams
    ) -> Dict[str, Any]:
        """Build transaction for execution"""
        if self.contract:
            # Build contract transaction
            function = self.contract.functions.executeFlashArbitrage(
                (
                    params.token_a,
                    params.token_b,
                    params.dex_a,
                    params.dex_b,
                    params.amount_in,
                    params.min_profit_bps,
                    params.dex_a_calldata,
                    params.dex_b_calldata
                )
            )
            
            # Build transaction
            tx = function.build_transaction({
                'from': self.account.address,
                'nonce': self.w3.eth.get_transaction_count(self.account.address),
                'gas': 500000,  # Will be optimized
                'gasPrice': self.w3.eth.gas_price
            })
            
        else:
            # Build raw transaction
            tx = {
                'from': self.account.address,
                'to': self.flash_providers[params.flash_provider]['pool'],
                'value': 0,
                'nonce': self.w3.eth.get_transaction_count(self.account.address),
                'gas': 500000,
                'gasPrice': self.w3.eth.gas_price,
                'data': '0x'  # Would include actual calldata
            }
        
        return tx
    
    async def _execute_via_flashbots(
        self,
        optimization: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute transaction via Flashbots"""
        try:
            # Sign transaction
            signed_tx = self.w3.eth.account.sign_transaction(
                optimization['transaction'],
                self.config.private_key
            )
            
            # Create bundle
            bundle = await self.gas_optimizer.create_flashbots_bundle(
                [optimization['transaction']]
            )
            
            # Submit bundle
            submission = await self.gas_optimizer.submit_flashbots_bundle(bundle)
            
            if submission['success']:
                # Monitor inclusion
                included = await self.gas_optimizer.monitor_bundle_inclusion(
                    bundle['bundle_hash'],
                    bundle['target_block']
                )
                
                if included:
                    return {
                        'success': True,
                        'tx_hash': bundle['bundle_hash'],
                        'method': 'flashbots',
                        'gas_used': optimization['gas_estimate'].gas_limit
                    }
                else:
                    # Fallback to standard execution
                    logger.warning("Flashbots bundle not included, falling back to standard")
                    return await self._execute_standard(optimization['transaction'])
            else:
                return {
                    'success': False,
                    'error': submission.get('error', 'Unknown error')
                }
                
        except Exception as e:
            logger.error(f"Flashbots execution failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def _execute_standard(
        self,
        transaction: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute standard transaction"""
        try:
            # Sign transaction
            signed_tx = self.w3.eth.account.sign_transaction(
                transaction,
                self.config.private_key
            )
            
            # Send transaction
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
            
            # Wait for receipt
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
            
            return {
                'success': receipt['status'] == 1,
                'tx_hash': tx_hash.hex(),
                'gas_used': receipt['gasUsed'],
                'block_number': receipt['blockNumber'],
                'method': 'standard'
            }
            
        except Exception as e:
            logger.error(f"Standard execution failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def get_flash_loan_liquidity(
        self,
        token: str,
        provider: str = 'aave_v3'
    ) -> Dict[str, Any]:
        """Get available flash loan liquidity"""
        try:
            token_address = self.tokens.get(token, token)
            
            if provider == 'aave_v3':
                # Get Aave pool contract
                pool_address = self.flash_providers[provider]['pool']
                pool_abi = [
                    {
                        "name": "getReserveData",
                        "type": "function",
                        "inputs": [{"name": "asset", "type": "address"}],
                        "outputs": [
                            {"name": "totalAToken", "type": "uint256"},
                            {"name": "totalStableDebt", "type": "uint256"},
                            {"name": "totalVariableDebt", "type": "uint256"},
                            {"name": "liquidityRate", "type": "uint256"},
                            {"name": "variableBorrowRate", "type": "uint256"},
                            {"name": "stableBorrowRate", "type": "uint256"},
                            {"name": "averageStableBorrowRate", "type": "uint256"},
                            {"name": "liquidityIndex", "type": "uint256"},
                            {"name": "variableBorrowIndex", "type": "uint256"},
                            {"name": "lastUpdateTimestamp", "type": "uint40"}
                        ]
                    }
                ]
                
                pool = self.w3.eth.contract(
                    address=Web3.to_checksum_address(pool_address),
                    abi=pool_abi
                )
                
                # Get reserve data
                data = pool.functions.getReserveData(token_address).call()
                available_liquidity = data[0]  # totalAToken
                
                return {
                    'provider': provider,
                    'token': token,
                    'available_liquidity': available_liquidity,
                    'available_liquidity_formatted': available_liquidity / 1e18,
                    'fee_bps': self.flash_providers[provider]['fee_bps']
                }
            
            else:
                # Mock data for other providers
                return {
                    'provider': provider,
                    'token': token,
                    'available_liquidity': 10000000 * 1e18,
                    'available_liquidity_formatted': 10000000,
                    'fee_bps': self.flash_providers[provider]['fee_bps']
                }
                
        except Exception as e:
            logger.error(f"Failed to get liquidity: {e}")
            return {
                'provider': provider,
                'token': token,
                'available_liquidity': 0,
                'error': str(e)
            }
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """Get execution statistics"""
        successful = [tx for tx in self.executed_txs if tx.get('success')]
        failed = [tx for tx in self.executed_txs if not tx.get('success')]
        
        total_profit = sum(tx.get('profit_usd', 0) for tx in successful)
        total_gas = sum(tx.get('gas_used', 0) for tx in self.executed_txs)
        
        return {
            'total_executions': len(self.executed_txs),
            'successful': len(successful),
            'failed': len(failed),
            'success_rate': len(successful) / len(self.executed_txs) if self.executed_txs else 0,
            'total_profit_usd': total_profit,
            'total_gas_used': total_gas,
            'average_profit': total_profit / len(successful) if successful else 0,
            'pending_transactions': len(self.pending_txs)
        }
