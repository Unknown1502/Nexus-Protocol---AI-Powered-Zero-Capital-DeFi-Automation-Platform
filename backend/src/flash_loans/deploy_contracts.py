"""
Smart Contract Deployment Script for Flash Loan Arbitrage
Handles deployment to various networks (mainnet, testnet, local)
"""

import json
import logging
import os
from typing import Dict, Optional, Any, List
from pathlib import Path
from web3 import Web3
from eth_account import Account
from solcx import compile_source, install_solc
import asyncio

logger = logging.getLogger(__name__)

class ContractDeployer:
    """
    Handles deployment of flash loan arbitrage contracts
    """
    
    def __init__(
        self,
        network: str = 'localhost',
        private_key: Optional[str] = None
    ):
        self.network = network
        self.private_key = private_key
        
        # Network configurations
        self.networks = {
            'localhost': {
                'rpc_url': 'http://127.0.0.1:8545',
                'chain_id': 31337,
                'gas_price': 20000000000,  # 20 gwei
                'contracts': {
                    'aave_pool': '0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2',
                    'swap_router': '0xE592427A0AEce92De3Edee1F18E0157C05861564'
                }
            },
            'goerli': {
                'rpc_url': 'https://goerli.infura.io/v3/YOUR_INFURA_KEY',
                'chain_id': 5,
                'gas_price': 30000000000,  # 30 gwei
                'contracts': {
                    'aave_pool': '0x368EedF3f56ad10b9bC57eed4Dac65B26Bb667f6',
                    'swap_router': '0xE592427A0AEce92De3Edee1F18E0157C05861564'
                }
            },
            'sepolia': {
                'rpc_url': 'https://sepolia.infura.io/v3/YOUR_INFURA_KEY',
                'chain_id': 11155111,
                'gas_price': 30000000000,
                'contracts': {
                    'aave_pool': '0x0496275d34753A48320CA58103d5220d394FF77F',
                    'swap_router': '0xE592427A0AEce92De3Edee1F18E0157C05861564'
                }
            },
            'mainnet': {
                'rpc_url': 'https://mainnet.infura.io/v3/YOUR_INFURA_KEY',
                'chain_id': 1,
                'gas_price': 50000000000,  # 50 gwei
                'contracts': {
                    'aave_pool': '0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2',
                    'swap_router': '0xE592427A0AEce92De3Edee1F18E0157C05861564'
                }
            }
        }
        
        # Setup Web3
        network_config = self.networks[network]
        self.w3 = Web3(Web3.HTTPProvider(network_config['rpc_url']))
        
        # Setup account
        if private_key:
            self.account = Account.from_key(private_key)
        else:
            # Use first account from local node
            if network == 'localhost' and self.w3.eth.accounts:
                self.account = self.w3.eth.accounts[0]
            else:
                raise ValueError("Private key required for non-local networks")
        
        # Contract paths
        self.contracts_dir = Path(__file__).parent / 'contracts'
        self.build_dir = Path(__file__).parent / 'build'
        self.build_dir.mkdir(exist_ok=True)
        
    async def deploy_all(self) -> Dict[str, Any]:
        """Deploy all contracts"""
        logger.info(f"🚀 Deploying contracts to {self.network}...")
        
        # Install Solidity compiler
        install_solc('0.8.19')
        
        # Deploy FlashArbitrage contract
        flash_arbitrage = await self.deploy_flash_arbitrage()
        
        # Deploy additional contracts if needed
        # ...
        
        # Save deployment info
        deployment_info = {
            'network': self.network,
            'contracts': {
                'FlashArbitrage': flash_arbitrage
            },
            'deployer': self.account.address if hasattr(self.account, 'address') else self.account
        }
        
        self._save_deployment_info(deployment_info)
        
        logger.info("✅ All contracts deployed successfully!")
        return deployment_info
    
    async def deploy_flash_arbitrage(self) -> Dict[str, Any]:
        """Deploy FlashArbitrage contract"""
        logger.info("Deploying FlashArbitrage contract...")
        
        # Read contract source
        contract_path = self.contracts_dir / 'FlashArbitrage.sol'
        with open(contract_path, 'r') as f:
            contract_source = f.read()
        
        # Read interfaces
        interfaces = self._load_interfaces()
        
        # Combine sources
        combined_source = interfaces + '\n\n' + contract_source
        
        # Compile contract
        compiled = compile_source(
            combined_source,
            output_values=['abi', 'bin'],
            solc_version='0.8.19'
        )
        
        # Get contract interface
        contract_id = list(compiled.keys())[0]
        contract_interface = compiled[contract_id]
        
        # Get constructor parameters
        network_config = self.networks[self.network]
        aave_pool = network_config['contracts']['aave_pool']
        swap_router = network_config['contracts']['swap_router']
        
        # Deploy contract
        contract = self.w3.eth.contract(
            abi=contract_interface['abi'],
            bytecode=contract_interface['bin']
        )
        
        # Build transaction
        constructor_tx = contract.constructor(
            aave_pool,
            swap_router
        ).build_transaction({
            'from': self.account.address if hasattr(self.account, 'address') else self.account,
            'nonce': self.w3.eth.get_transaction_count(
                self.account.address if hasattr(self.account, 'address') else self.account
            ),
            'gas': 3000000,
            'gasPrice': self.networks[self.network]['gas_price']
        })
        
        # Sign and send transaction
        if hasattr(self.account, 'sign_transaction'):
            signed_tx = self.account.sign_transaction(constructor_tx)
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        else:
            tx_hash = self.w3.eth.send_transaction(constructor_tx)
        
        # Wait for receipt
        logger.info(f"Waiting for deployment transaction: {tx_hash.hex()}")
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        contract_address = receipt['contractAddress']
        logger.info(f"✅ FlashArbitrage deployed at: {contract_address}")
        
        # Save ABI and address
        deployment_data = {
            'address': contract_address,
            'abi': contract_interface['abi'],
            'tx_hash': tx_hash.hex(),
            'block_number': receipt['blockNumber'],
            'gas_used': receipt['gasUsed']
        }
        
        # Save to file
        with open(self.build_dir / 'FlashArbitrage.json', 'w') as f:
            json.dump(deployment_data, f, indent=2)
        
        return deployment_data
    
    def _load_interfaces(self) -> str:
        """Load all interface files"""
        interfaces_dir = self.contracts_dir / 'interfaces'
        combined = ""
        
        # Order matters for dependencies
        interface_files = [
            'IERC20.sol',
            'IFlashLoanReceiver.sol',
            'IAavePool.sol',
            'ISwapRouter.sol'
        ]
        
        for filename in interface_files:
            filepath = interfaces_dir / filename
            if filepath.exists():
                with open(filepath, 'r') as f:
                    # Remove pragma and license from interfaces (keep only from main)
                    content = f.read()
                    lines = content.split('\n')
                    filtered_lines = [
                        line for line in lines 
                        if not line.startswith('// SPDX-License-Identifier:') 
                        and not line.startswith('pragma solidity')
                    ]
                    combined += '\n'.join(filtered_lines) + '\n\n'
        
        return combined
    
    def _save_deployment_info(self, info: Dict[str, Any]):
        """Save deployment information"""
        filename = f'deployment_{self.network}.json'
        filepath = self.build_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump(info, f, indent=2)
        
        logger.info(f"Deployment info saved to {filepath}")
    
    async def verify_contract(
        self,
        contract_address: str,
        constructor_args: List[Any]
    ) -> bool:
        """Verify contract on Etherscan"""
        if self.network == 'localhost':
            logger.info("Skipping verification for localhost")
            return True
        
        logger.info(f"Verifying contract at {contract_address}...")
        
        # This would use Etherscan API for verification
        # Simplified for demonstration
        
        return True
    
    async def setup_contract(self, contract_address: str) -> bool:
        """Setup contract after deployment"""
        logger.info(f"Setting up contract at {contract_address}...")
        
        # Load ABI
        with open(self.build_dir / 'FlashArbitrage.json', 'r') as f:
            deployment_data = json.load(f)
        
        contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(contract_address),
            abi=deployment_data['abi']
        )
        
        # Check if contract is ready
        is_ready = contract.functions.isReady().call()
        logger.info(f"Contract ready: {is_ready}")
        
        # Additional setup if needed
        # ...
        
        return True
    
    def get_deployed_contract(self, contract_name: str = 'FlashArbitrage') -> Optional[Dict]:
        """Get deployed contract information"""
        deployment_file = self.build_dir / f'deployment_{self.network}.json'
        
        if not deployment_file.exists():
            return None
        
        with open(deployment_file, 'r') as f:
            deployment_info = json.load(f)
        
        return deployment_info.get('contracts', {}).get(contract_name)


async def main():
    """Main deployment function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Deploy Flash Loan Arbitrage Contracts')
    parser.add_argument('--network', default='localhost', help='Network to deploy to')
    parser.add_argument('--private-key', help='Private key for deployment')
    parser.add_argument('--verify', action='store_true', help='Verify contracts on Etherscan')
    
    args = parser.parse_args()
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Deploy contracts
    deployer = ContractDeployer(
        network=args.network,
        private_key=args.private_key
    )
    
    deployment_info = await deployer.deploy_all()
    
    # Verify if requested
    if args.verify and args.network != 'localhost':
        for contract_name, contract_info in deployment_info['contracts'].items():
            await deployer.verify_contract(
                contract_info['address'],
                []  # Constructor args
            )
    
    # Setup contracts
    for contract_name, contract_info in deployment_info['contracts'].items():
        await deployer.setup_contract(contract_info['address'])
    
    print("\n" + "="*50)
    print("DEPLOYMENT COMPLETE!")
    print("="*50)
    print(f"Network: {args.network}")
    print(f"Deployer: {deployment_info['deployer']}")
    print("\nDeployed Contracts:")
    for name, info in deployment_info['contracts'].items():
        print(f"  {name}: {info['address']}")
    print("="*50)


if __name__ == '__main__':
    asyncio.run(main())
