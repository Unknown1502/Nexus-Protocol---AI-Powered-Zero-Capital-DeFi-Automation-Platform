const hre = require("hardhat");

async function main() {
  console.log("🚀 Deploying Flash Loan Arbitrage Contracts...");

  // Get deployer account
  const [deployer] = await hre.ethers.getSigners();
  console.log("Deploying contracts with account:", deployer.address);
  
  const balance = await deployer.provider.getBalance(deployer.address);
  console.log("Account balance:", hre.ethers.formatEther(balance), "ETH");

  // Deploy FlashArbitrage contract
  console.log("\n📝 Deploying FlashArbitrage contract...");
  
  // Aave V3 Pool address on Sepolia
  const AAVE_POOL_SEPOLIA = "0x6Ae43d3271ff6888e7Fc43Fd7321a503ff738951";
  // Uniswap V3 SwapRouter on Sepolia  
  const SWAP_ROUTER_SEPOLIA = "0x3bFA4769FB09eefC5a80d6E87c3B9C650f7Ae48E";

  const FlashArbitrage = await hre.ethers.getContractFactory("FlashArbitrage");
  const flashArbitrage = await FlashArbitrage.deploy(
    AAVE_POOL_SEPOLIA,
    SWAP_ROUTER_SEPOLIA
  );

  await flashArbitrage.waitForDeployment();
  const contractAddress = await flashArbitrage.getAddress();

  console.log("✅ FlashArbitrage deployed to:", contractAddress);
  
  // Verify the contract is ready
  const isReady = await flashArbitrage.isReady();
  console.log("Contract ready status:", isReady);
  
  const version = await flashArbitrage.version();
  console.log("Contract version:", version);

  // Save deployment info
  const deploymentInfo = {
    network: hre.network.name,
    chainId: hre.network.config.chainId,
    deployer: deployer.address,
    contracts: {
      FlashArbitrage: contractAddress
    },
    aavePool: AAVE_POOL_SEPOLIA,
    swapRouter: SWAP_ROUTER_SEPOLIA,
    timestamp: new Date().toISOString()
  };

  const fs = require("fs");
  fs.writeFileSync(
    "deployment.json",
    JSON.stringify(deploymentInfo, null, 2)
  );

  console.log("\n📋 Deployment Summary:");
  console.log("========================");
  console.log(`Network: ${hre.network.name}`);
  console.log(`FlashArbitrage: ${contractAddress}`);
  console.log(`Deployer: ${deployer.address}`);
  console.log("========================");
  
  console.log("\n💡 Next Steps:");
  console.log("1. Verify contract on Etherscan:");
  console.log(`   npx hardhat verify --network ${hre.network.name} ${contractAddress} "${AAVE_POOL_SEPOLIA}" "${SWAP_ROUTER_SEPOLIA}"`);
  console.log("2. Fund contract with gas money (no trading capital needed!)");
  console.log("3. Start flash arbitrage bot:");
  console.log("   python backend/src/flash_loans/flash_loan_executor_v2.py");
  
  console.log("\n✅ Deployment complete!");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
