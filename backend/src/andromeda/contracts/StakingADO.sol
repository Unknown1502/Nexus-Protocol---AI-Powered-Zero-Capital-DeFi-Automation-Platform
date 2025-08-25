// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "./interfaces/IADO.sol";
import "./interfaces/IERC20.sol";

/**
 * @title StakingADO
 * @notice Andromeda ADO for staking and yield generation
 * @dev Implements staking logic with rewards distribution
 */
contract StakingADO is IADO {
    // State variables
    IERC20 public stakingToken;
    IERC20 public rewardToken;
    address public owner;
    uint256 public totalStaked;
    uint256 public rewardRate; // Rewards per block
    uint256 public lastUpdateBlock;
    bool public paused;

    // Staker information
    struct Staker {
        uint256 balance;
        uint256 rewards;
        uint256 lastUpdate;
    }

    mapping(address => Staker) public stakers;

    // Events
    event Staked(address indexed user, uint256 amount);
    event Unstaked(address indexed user, uint256 amount);
    event RewardPaid(address indexed user, uint256 reward);
    event StakingPaused(bool status);
    
    // Modifiers
    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner");
        _;
    }

    modifier notPaused() {
        require(!paused, "Staking is paused");
        _;
    }

    /**
     * @notice Initialize the Staking ADO
     * @param _stakingToken Token to be staked
     * @param _rewardToken Token for rewards
     * @param _rewardRate Rate of rewards per block
     */
    constructor(
        address _stakingToken,
        address _rewardToken,
        uint256 _rewardRate
    ) {
        require(_stakingToken != address(0), "Invalid staking token");
        require(_rewardToken != address(0), "Invalid reward token");
        require(_rewardRate > 0, "Invalid reward rate");

        stakingToken = IERC20(_stakingToken);
        rewardToken = IERC20(_rewardToken);
        rewardRate = _rewardRate;
        owner = msg.sender;
    }

    /**
     * @notice Stake tokens
     * @param amount Amount of tokens to stake
     */
    function stake(uint256 amount) external notPaused {
        require(amount > 0, "Cannot stake 0");
        
        // Update rewards before staking
        updateRewards(msg.sender);
        
        // Transfer tokens to contract
        require(stakingToken.transferFrom(msg.sender, address(this), amount), "Transfer failed");
        
        // Update staker information
        stakers[msg.sender].balance += amount;
        totalStaked += amount;

        emit Staked(msg.sender, amount);
    }

    /**
     * @notice Unstake tokens
     * @param amount Amount of tokens to unstake
     */
    function unstake(uint256 amount) external notPaused {
        require(amount > 0, "Cannot unstake 0");
        require(stakers[msg.sender].balance >= amount, "Insufficient balance");

        // Update rewards before unstaking
        updateRewards(msg.sender);
        
        // Update staker information
        stakers[msg.sender].balance -= amount;
        totalStaked -= amount;

        // Transfer tokens back to staker
        require(stakingToken.transfer(msg.sender, amount), "Transfer failed");

        emit Unstaked(msg.sender, amount);
    }

    /**
     * @notice Update rewards for a staker
     * @param stakerAddress Address of the staker
     */
    function updateRewards(address stakerAddress) internal {
        Staker storage staker = stakers[stakerAddress];
        uint256 reward = calculateReward(stakerAddress);
        staker.rewards += reward;
        staker.lastUpdate = block.number;
    }

    /**
     * @notice Calculate rewards for a staker
     * @param stakerAddress Address of the staker
     * @return uint256 Total rewards
     */
    function calculateReward(address stakerAddress) public view returns (uint256) {
        Staker storage staker = stakers[stakerAddress];
        uint256 blocksStaked = block.number - staker.lastUpdate;
        return (staker.balance * rewardRate * blocksStaked) / 1e18; // Adjust for precision
    }

    /**
     * @notice Claim rewards
     */
    function claimRewards() external notPaused {
        updateRewards(msg.sender);
        uint256 reward = stakers[msg.sender].rewards;
        require(reward > 0, "No rewards to claim");

        stakers[msg.sender].rewards = 0;
        require(rewardToken.transfer(msg.sender, reward), "Transfer failed");

        emit RewardPaid(msg.sender, reward);
    }

    /**
     * @notice Pause/unpause staking
     * @param status Pause status
     */
    function setPaused(bool status) external onlyOwner {
        paused = status;
        emit StakingPaused(status);
    }

    // IADO interface implementation
    function execute(bytes calldata data) external override returns (bytes memory) {
        // Decode and execute ADO-specific operations
        (string memory operation, bytes memory params) = abi.decode(data, (string, bytes));
        
        if (keccak256(bytes(operation)) == keccak256("stake")) {
            (uint256 amount) = abi.decode(params, (uint256));
            stake(amount);
            return abi.encode(true);
        }
        
        revert("Unknown operation");
    }
    
    function getType() external pure override returns (string memory) {
        return "StakingADO";
    }
    
    function getVersion() external pure override returns (string memory) {
        return "1.0.0";
    }
    
    // Receive ETH
    receive() external payable {}
}
