#!/usr/bin/env python3
"""
Deploy Flash Loan Smart Contracts to Ethereum Testnets
Supports Sepolia and Goerli testnets
"""

import json
import os
from pathlib import Path
from web3 import Web3
from eth_account import Account
from solcx import compile_source, install_solc
import time

print("=" * 60)
print("DEPLOYING FLASH LOAN CONTRACTS TO TESTNET")
print("=" * 60)

# Install Solidity compiler
print("\n1. Installing Solidity compiler...")
try:
    install_solc('0.8.19')
    print("   Solidity 0.8.19 installed")
except:
    print("   Solidity compiler already installed")

# Testnet configurations
TESTNETS = {
    'sepolia': {
        'rpc': 'https://sepolia.infura.io/v3/YOUR_INFURA_KEY',
        'chain_id': 11155111,
        'explorer': 'https://sepolia.etherscan.io',
        'aave_pool': '0x0496275d34753A48320CA58103d5220d394FF77F',  # Aave V3 Sepolia
        'swap_router': '0x3bFA4769FB09eefC5a80d6E87c3B9C650f7Ae48E'  # Uniswap V3 Sepolia
    },
    'goerli': {
        'rpc': 'https://goerli.infura.io/v3/YOUR_INFURA_KEY',
        'chain_id': 5,
        'explorer': 'https://goerli.etherscan.io',
        'aave_pool': '0x368EedF3f56ad10b9bC57eed4Dac65B26Bb667f6',  # Aave V3 Goerli
        'swap_router': '0x3bFA4769FB09eefC5a80d6E87c3B9C650f7Ae48E'  # Uniswap V3 Goerli
    }
}

def load_contract_source():
    """Load and prepare contract source code"""
    print("\n2. Loading contract source...")
    
    contracts_dir = Path("backend/src/flash_loans/contracts")
    
    # Read main contract
    with open(contracts_dir / "FlashArbitrage.sol", 'r') as f:
        main_contract = f.read()
    
    # Read interfaces
    interfaces = {}
    interfaces_dir = contracts_dir / "interfaces"
    for interface_file in interfaces_dir.glob("*.sol"):
        with open(interface_file, 'r') as f:
            interfaces[interface_file.stem] = f.read()
    
    # Combine sources (simplified - in production use proper imports)
    combined_source = """
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

// Interfaces
interface IERC20 {
    function totalSupply() external view returns (uint256);
    function balanceOf(address account) external view returns (uint256);
    function transfer(address recipient, uint256 amount) external returns (bool);
    function allowance(address owner, address spender) external view returns (uint256);
    function approve(address spender, uint256 amount) external returns (bool);
    function transferFrom(address sender, address recipient, uint256 amount) external returns (bool);
}

interface IFlashLoanReceiver {
    function executeOperation(
        address asset,
        uint256 amount,
        uint256 premium,
        address initiator,
        bytes calldata params
    ) external returns (bool);
}

interface IAavePool {
    function flashLoanSimple(
        address receiverAddress,
        address asset,
        uint256 amount,
        bytes calldata params,
        uint16 referralCode
    ) external;
}

interface ISwapRouter {
    struct ExactInputSingleParams {
        address tokenIn;
        address tokenOut;
        uint24 fee;
        address recipient;
        uint256 deadline;
        uint256 amountIn;
        uint256 amountOutMinimum;
        uint160 sqrtPriceLimitX96;
    }
    
    function exactInputSingle(ExactInputSingleParams calldata params)
        external
        payable
        returns (uint256 amountOut);
}

""" + main_contract.replace('import "./interfaces/', '// import removed: ')
    
    return combined_source

def compile_contract(source_code):
    """Compile the smart contract"""
    print("\n3. Compiling contract...")
    
    try:
        compiled_sol = compile_source(
            source_code,
            output_values=['abi', 'bin'],
            solc_version='0.8.19'
        )
        
        # Get the contract interface
        contract_id, contract_interface = compiled_sol.popitem()
        
        print("   Contract compiled successfully")
        return contract_interface
    except Exception as e:
        print(f"   Compilation error: {e}")
        return None

def deploy_contract(w3, account, contract_interface, testnet_config):
    """Deploy contract to testnet"""
    print("\n4. Deploying contract...")
    
    # Get contract
    contract = w3.eth.contract(
        abi=contract_interface['abi'],
        bytecode=contract_interface['bin']
    )
    
    # Build constructor transaction
    constructor_tx = contract.constructor(
        testnet_config['aave_pool'],
        testnet_config['swap_router']
    ).build_transaction({
        'chainId': testnet_config['chain_id'],
        'from': account.address,
        'gas': 3000000,
        'gasPrice': w3.eth.gas_price,
        'nonce': w3.eth.get_transaction_count(account.address),
    })
    
    # Sign transaction
    signed_tx = account.sign_transaction(constructor_tx)
    
    # Send transaction
    print(f"   Sending transaction from {account.address}")
    tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
    
    print(f"   Transaction hash: {tx_hash.hex()}")
    print("   Waiting for confirmation...")
    
    # Wait for receipt
    tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=300)
    
    if tx_receipt.status == 1:
        contract_address = tx_receipt.contractAddress
        print(f"   Contract deployed at: {contract_address}")
        print(f"   View on explorer: {testnet_config['explorer']}/address/{contract_address}")
        return contract_address, contract_interface['abi']
    else:
        print("   Deployment failed!")
        return None, None

def save_deployment_info(network, contract_address, abi):
    """Save deployment information"""
    deployment_info = {
        'network': network,
        'contract_address': contract_address,
        'deployment_time': time.time(),
        'abi': abi
    }
    
    deployment_file = Path(f"backend/deployments/{network}_deployment.json")
    deployment_file.parent.mkdir(exist_ok=True)
    
    with open(deployment_file, 'w') as f:
        json.dump(deployment_info, f, indent=2)
    
    print(f"\n5. Deployment info saved to: {deployment_file}")

def verify_contract(contract_address, network):
    """Generate verification instructions"""
    print("\n6. Contract Verification Instructions:")
    print("   To verify on Etherscan:")
    print(f"   1. Go to {TESTNETS[network]['explorer']}/address/{contract_address}#code")
    print("   2. Click 'Verify and Publish'")
    print("   3. Select Solidity 0.8.19")
    print("   4. Upload the contract source")
    print("   5. Add constructor arguments")

def main():
    """Main deployment function"""
    
    # Get network choice
    print("\nSelect testnet:")
    print("1. Sepolia")
    print("2. Goerli")
    
    choice = input("\nEnter choice (1 or 2): ").strip()
    
    if choice == '1':
        network = 'sepolia'
    elif choice == '2':
        network = 'goerli'
    else:
        print("Invalid choice")
        return
    
    testnet_config = TESTNETS[network]
    
    # Get private key
    print("\nEnter your testnet wallet private key (or press Enter to use .env):")
    private_key = input().strip()
    
    if not private_key:
        # Try to load from .env
        env_file = Path("backend/.env")
        if env_file.exists():
            with open(env_file, 'r') as f:
                for line in f:
                    if line.startswith('PRIVATE_KEY='):
                        private_key = line.split('=')[1].strip()
                        break
    
    if not private_key:
        print("No private key provided")
        return
    
    # Get RPC URL
    print("\nEnter RPC URL (or press Enter to use default):")
    rpc_url = input().strip()
    
    if not rpc_url:
        rpc_url = testnet_config['rpc']
        if 'YOUR_INFURA_KEY' in rpc_url:
            print("Please enter your Infura API key:")
            infura_key = input().strip()
            rpc_url = rpc_url.replace('YOUR_INFURA_KEY', infura_key)
    
    # Connect to network
    print(f"\nConnecting to {network}...")
    w3 = Web3(Web3.HTTPProvider(rpc_url))
    
    if not w3.is_connected():
        print("Failed to connect to network")
        return
    
    print(f"Connected to {network}")
    
    # Create account
    account = Account.from_key(private_key)
    
    # Check balance
    balance = w3.eth.get_balance(account.address)
    balance_eth = w3.from_wei(balance, 'ether')
    
    print(f"Account: {account.address}")
    print(f"Balance: {balance_eth} ETH")
    
    if balance_eth < 0.01:
        print("\nInsufficient balance for deployment")
        print(f"Get testnet ETH from: https://{network}-faucet.com")
        return
    
    # Load and compile contract
    source_code = load_contract_source()
    contract_interface = compile_contract(source_code)
    
    if not contract_interface:
        print("Compilation failed")
        return
    
    # Deploy contract
    contract_address, abi = deploy_contract(w3, account, contract_interface, testnet_config)
    
    if contract_address:
        # Save deployment info
        save_deployment_info(network, contract_address, abi)
        
        # Verification instructions
        verify_contract(contract_address, network)
        
        print("\n" + "=" * 60)
        print("DEPLOYMENT SUCCESSFUL")
        print("=" * 60)
        print(f"Network: {network}")
        print(f"Contract: {contract_address}")
        print(f"Explorer: {testnet_config['explorer']}/address/{contract_address}")
        
        print("\nNext steps:")
        print("1. Verify contract on Etherscan")
        print("2. Test flash loan functionality")
        print("3. Monitor for transactions")
    else:
        print("\nDeployment failed")

if __name__ == "__main__":
    main()
