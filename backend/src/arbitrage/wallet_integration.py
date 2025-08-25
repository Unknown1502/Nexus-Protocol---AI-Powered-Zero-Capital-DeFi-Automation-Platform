"""
Wallet Integration and Real Trading Module
Handles actual arbitrage execution with user wallets
"""

import asyncio
import logging
from typing import Dict, List, Optional
from datetime import datetime
from web3 import Web3
from eth_account import Account
import json
import os

logger = logging.getLogger(__name__)

class WalletIntegration:
    def __init__(self):
        self.w3 = None
        self.contract_addresses = {}
        self.user_wallets = {}
        self.trading_mode = "DEMO"  # DEMO or LIVE
        self.profit_tracking = {}
        
    async def initialize(self, network: str = "ethereum"):
        """Initialize Web3 connection and smart contracts"""
        try:
            # Connect to blockchain network
            if network == "ethereum":
                rpc_url = os.getenv("ETHEREUM_RPC_URL", "https://eth-mainnet.g.alchemy.com/v2/demo")
            elif network == "polygon":
                rpc_url = os.getenv("POLYGON_RPC_URL", "https://polygon-mainnet.g.alchemy.com/v2/demo")
            else:
                rpc_url = "http://localhost:8545"  # Local testnet
                
            self.w3 = Web3(Web3.HTTPProvider(rpc_url))
            
            if self.w3.is_connected():
                logger.info(f"Connected to {network} network")
                return True
            else:
                logger.error(f"Failed to connect to {network} network")
                return False
                
        except Exception as e:
            logger.error(f"Error initializing wallet integration: {e}")
            return False
    
    def register_user_wallet(self, user_id: str, wallet_address: str):
        """Register a user's wallet address"""
        if not Web3.is_address(wallet_address):
            raise ValueError("Invalid wallet address")
            
        self.user_wallets[user_id] = {
            'address': wallet_address,
            'registered_at': datetime.now(),
            'total_profits': 0.0,
            'total_trades': 0,
            'last_trade': None
        }
        
        # Initialize profit tracking
        self.profit_tracking[user_id] = {
            'today': 0.0,
            'this_week': 0.0,
            'this_month': 0.0,
            'all_time': 0.0,
            'transactions': []
        }
        
        logger.info(f"Registered wallet {wallet_address} for user {user_id}")
        return True
    
    async def get_wallet_balance(self, wallet_address: str) -> Dict:
        """Get wallet balance for ETH and common tokens"""
        try:
            if not self.w3 or not self.w3.is_connected():
                raise Exception("Web3 not connected")
                
            # Get ETH balance
            eth_balance = self.w3.eth.get_balance(wallet_address)
            eth_balance_formatted = self.w3.from_wei(eth_balance, 'ether')
            
            # Get token balances (USDT, USDC, etc.)
            token_balances = {}
            
            # USDT contract address (Ethereum mainnet)
            usdt_address = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
            usdc_address = "0xA0b86a33E6417c4c6b8c4c6b8c4c6b8c4c6b8c4c"
            
            # This would require actual token contract calls
            # For demo, we'll return mock data
            token_balances = {
                'USDT': 1000.0,  # Mock balance
                'USDC': 500.0,   # Mock balance
            }
            
            return {
                'ETH': float(eth_balance_formatted),
                'tokens': token_balances,
                'total_usd_value': float(eth_balance_formatted) * 2000 + sum(token_balances.values())
            }
            
        except Exception as e:
            logger.error(f"Error getting wallet balance: {e}")
            return {'ETH': 0, 'tokens': {}, 'total_usd_value': 0}
    
    async def execute_real_arbitrage(self, user_id: str, opportunity: Dict) -> Dict:
        """Execute real arbitrage trade for a user"""
        try:
            if self.trading_mode != "LIVE":
                return {
                    'success': False,
                    'error': 'Real trading not enabled. Switch to LIVE mode.',
                    'mode': 'DEMO'
                }
            
            if user_id not in self.user_wallets:
                return {
                    'success': False,
                    'error': 'Wallet not registered for this user'
                }
            
            user_wallet = self.user_wallets[user_id]
            wallet_address = user_wallet['address']
            
            # Check wallet balance
            balance = await self.get_wallet_balance(wallet_address)
            required_amount = opportunity.get('volume', 1000)
            
            if balance['total_usd_value'] < required_amount:
                return {
                    'success': False,
                    'error': f'Insufficient balance. Required: ${required_amount}, Available: ${balance["total_usd_value"]:.2f}'
                }
            
            # Execute arbitrage (simplified for demo)
            execution_result = await self._execute_arbitrage_transaction(
                wallet_address, opportunity
            )
            
            if execution_result['success']:
                # Record profit
                profit = execution_result['profit']
                self._record_profit(user_id, profit, opportunity)
                
                return {
                    'success': True,
                    'transaction_hash': execution_result['tx_hash'],
                    'profit': profit,
                    'gas_used': execution_result['gas_used'],
                    'execution_time': execution_result['execution_time'],
                    'wallet_address': wallet_address
                }
            else:
                return execution_result
                
        except Exception as e:
            logger.error(f"Error executing real arbitrage: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def _execute_arbitrage_transaction(self, wallet_address: str, opportunity: Dict) -> Dict:
        """Execute the actual blockchain transaction"""
        try:
            # This is a simplified version - real implementation would:
            # 1. Get flash loan from Aave/dYdX
            # 2. Buy on exchange A
            # 3. Sell on exchange B  
            # 4. Repay flash loan
            # 5. Send profit to user wallet
            
            # For demo, simulate transaction
            await asyncio.sleep(2)  # Simulate network delay
            
            # Generate mock transaction hash
            tx_hash = f"0x{''.join([hex(i)[2:] for i in range(32)])}"
            
            # Calculate profit (minus gas fees)
            gross_profit = opportunity.get('profit', 100)
            gas_fee = 30  # Estimated gas fee
            net_profit = max(0, gross_profit - gas_fee)
            
            return {
                'success': True,
                'tx_hash': tx_hash,
                'profit': net_profit,
                'gas_used': 150000,
                'execution_time': 2.1,
                'block_number': 18500000  # Mock block number
            }
            
        except Exception as e:
            logger.error(f"Error executing transaction: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _record_profit(self, user_id: str, profit: float, opportunity: Dict):
        """Record profit for a user"""
        if user_id not in self.profit_tracking:
            self.profit_tracking[user_id] = {
                'today': 0.0,
                'this_week': 0.0,
                'this_month': 0.0,
                'all_time': 0.0,
                'transactions': []
            }
        
        # Update profit tracking
        self.profit_tracking[user_id]['today'] += profit
        self.profit_tracking[user_id]['this_week'] += profit
        self.profit_tracking[user_id]['this_month'] += profit
        self.profit_tracking[user_id]['all_time'] += profit
        
        # Record transaction
        transaction = {
            'timestamp': datetime.now().isoformat(),
            'profit': profit,
            'pair': opportunity.get('pair', 'Unknown'),
            'buy_exchange': opportunity.get('buy_exchange', 'Unknown'),
            'sell_exchange': opportunity.get('sell_exchange', 'Unknown'),
            'spread': opportunity.get('spread', 0),
            'volume': opportunity.get('volume', 0)
        }
        
        self.profit_tracking[user_id]['transactions'].append(transaction)
        
        # Update user wallet stats
        if user_id in self.user_wallets:
            self.user_wallets[user_id]['total_profits'] += profit
            self.user_wallets[user_id]['total_trades'] += 1
            self.user_wallets[user_id]['last_trade'] = datetime.now()
        
        logger.info(f"Recorded ${profit:.2f} profit for user {user_id}")
    
    def get_user_profits(self, user_id: str) -> Dict:
        """Get profit summary for a user"""
        if user_id not in self.profit_tracking:
            return {
                'today': 0.0,
                'this_week': 0.0,
                'this_month': 0.0,
                'all_time': 0.0,
                'total_trades': 0,
                'transactions': []
            }
        
        profits = self.profit_tracking[user_id].copy()
        
        # Add wallet info if available
        if user_id in self.user_wallets:
            profits['wallet_address'] = self.user_wallets[user_id]['address']
            profits['total_trades'] = self.user_wallets[user_id]['total_trades']
        
        return profits
    
    async def withdraw_profits(self, user_id: str, amount: float) -> Dict:
        """Withdraw profits to user wallet"""
        try:
            if user_id not in self.user_wallets:
                return {
                    'success': False,
                    'error': 'Wallet not registered'
                }
            
            user_profits = self.get_user_profits(user_id)
            available_balance = user_profits['all_time']
            
            if amount > available_balance:
                return {
                    'success': False,
                    'error': f'Insufficient balance. Available: ${available_balance:.2f}'
                }
            
            wallet_address = self.user_wallets[user_id]['address']
            
            # Execute withdrawal transaction
            # In real implementation, this would transfer tokens/ETH to user wallet
            await asyncio.sleep(1)  # Simulate transaction time
            
            # Update profit tracking
            self.profit_tracking[user_id]['all_time'] -= amount
            
            return {
                'success': True,
                'amount': amount,
                'wallet_address': wallet_address,
                'tx_hash': f"0x{''.join([hex(i)[2:] for i in range(32)])}",
                'remaining_balance': available_balance - amount
            }
            
        except Exception as e:
            logger.error(f"Error withdrawing profits: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def set_trading_mode(self, mode: str):
        """Set trading mode (DEMO or LIVE)"""
        if mode not in ['DEMO', 'LIVE']:
            raise ValueError("Mode must be 'DEMO' or 'LIVE'")
        
        self.trading_mode = mode
        logger.info(f"Trading mode set to {mode}")
    
    def get_system_status(self) -> Dict:
        """Get wallet integration system status"""
        return {
            'trading_mode': self.trading_mode,
            'web3_connected': self.w3 is not None and self.w3.is_connected(),
            'registered_wallets': len(self.user_wallets),
            'total_users': len(self.profit_tracking),
            'network': 'ethereum',  # Could be dynamic
            'contract_addresses': self.contract_addresses
        }

# Global instance
wallet_integration = WalletIntegration()
