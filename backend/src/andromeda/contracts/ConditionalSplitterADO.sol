// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "./interfaces/IADO.sol";
import "./interfaces/IERC20.sol";

/**
 * @title ConditionalSplitterADO
 * @notice Andromeda ADO for conditional profit distribution with complex routing logic
 * @dev Implements sophisticated fund splitting based on configurable conditions
 */
contract ConditionalSplitterADO is IADO {
    // Structs
    struct Recipient {
        address addr;
        uint256 percentage;  // Basis points (10000 = 100%)
        uint256 minAmount;   // Minimum amount to receive
        uint256 maxAmount;   // Maximum amount to receive (0 = unlimited)
        bool isActive;
    }
    
    struct Condition {
        uint256 threshold;   // Amount threshold
        uint256[] recipientIds;  // Recipients for this condition
        bool isActive;
    }
    
    // State variables
    address public owner;
    uint256 public totalDistributed;
    uint256 public recipientCount;
    uint256 public conditionCount;
    bool public paused;
    
    // Mappings
    mapping(uint256 => Recipient) public recipients;
    mapping(uint256 => Condition) public conditions;
    mapping(address => uint256) public totalReceived;
    mapping(address => mapping(address => uint256)) public tokenBalances;
    
    // Events
    event RecipientAdded(uint256 indexed id, address indexed recipient, uint256 percentage);
    event RecipientUpdated(uint256 indexed id, uint256 percentage, bool isActive);
    event ConditionAdded(uint256 indexed id, uint256 threshold, uint256[] recipientIds);
    event FundsDistributed(address indexed token, uint256 amount, uint256 conditionId);
    event DirectDistribution(address indexed recipient, address indexed token, uint256 amount);
    event EmergencyWithdraw(address indexed owner, address indexed token, uint256 amount);
    
    // Modifiers
    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner");
        _;
    }
    
    modifier notPaused() {
        require(!paused, "Splitter paused");
        _;
    }
    
    /**
     * @notice Initialize the conditional splitter ADO
     */
    constructor() {
        owner = msg.sender;
    }
    
    /**
     * @notice Add a new recipient
     * @param addr Recipient address
     * @param percentage Share percentage in basis points
     * @param minAmount Minimum amount to receive
     * @param maxAmount Maximum amount to receive (0 = unlimited)
     */
    function addRecipient(
        address addr,
        uint256 percentage,
        uint256 minAmount,
        uint256 maxAmount
    ) external onlyOwner returns (uint256) {
        require(addr != address(0), "Invalid address");
        require(percentage > 0 && percentage <= 10000, "Invalid percentage");
        require(maxAmount == 0 || maxAmount >= minAmount, "Invalid amounts");
        
        uint256 id = recipientCount++;
        recipients[id] = Recipient({
            addr: addr,
            percentage: percentage,
            minAmount: minAmount,
            maxAmount: maxAmount,
            isActive: true
        });
        
        emit RecipientAdded(id, addr, percentage);
        return id;
    }
    
    /**
     * @notice Add a new condition with recipients
     * @param threshold Amount threshold for this condition
     * @param recipientIds Array of recipient IDs for this condition
     */
    function addCondition(
        uint256 threshold,
        uint256[] calldata recipientIds
    ) external onlyOwner returns (uint256) {
        require(recipientIds.length > 0, "No recipients");
        
        // Validate recipients and total percentage
        uint256 totalPercentage = 0;
        for (uint256 i = 0; i < recipientIds.length; i++) {
            require(recipients[recipientIds[i]].isActive, "Inactive recipient");
            totalPercentage += recipients[recipientIds[i]].percentage;
        }
        require(totalPercentage == 10000, "Percentages must sum to 100%");
        
        uint256 id = conditionCount++;
        conditions[id] = Condition({
            threshold: threshold,
            recipientIds: recipientIds,
            isActive: true
        });
        
        emit ConditionAdded(id, threshold, recipientIds);
        return id;
    }
    
    /**
     * @notice Distribute funds based on conditions
     * @param token Token to distribute (address(0) for ETH)
     * @param amount Amount to distribute
     */
    function distribute(address token, uint256 amount) external notPaused {
        require(amount > 0, "Invalid amount");
        
        // Find applicable condition
        uint256 conditionId = findApplicableCondition(amount);
        require(conditions[conditionId].isActive, "No active condition");
        
        // Get funds
        if (token == address(0)) {
            require(msg.value == amount, "Incorrect ETH amount");
        } else {
            require(IERC20(token).transferFrom(msg.sender, address(this), amount), "Transfer failed");
        }
        
        // Distribute to recipients
        uint256[] memory recipientIds = conditions[conditionId].recipientIds;
        uint256 remaining = amount;
        
        for (uint256 i = 0; i < recipientIds.length; i++) {
            Recipient memory recipient = recipients[recipientIds[i]];
            if (!recipient.isActive) continue;
            
            uint256 share = (amount * recipient.percentage) / 10000;
            
            // Apply min/max constraints
            if (share < recipient.minAmount) {
                share = recipient.minAmount;
            }
            if (recipient.maxAmount > 0 && share > recipient.maxAmount) {
                share = recipient.maxAmount;
            }
            
            // Ensure we don't exceed remaining amount
            if (share > remaining) {
                share = remaining;
            }
            
            if (share > 0) {
                transferFunds(token, recipient.addr, share);
                totalReceived[recipient.addr] += share;
                tokenBalances[recipient.addr][token] += share;
                remaining -= share;
            }
        }
        
        // Handle any remaining dust
        if (remaining > 0) {
            // Send to first recipient
            Recipient memory firstRecipient = recipients[recipientIds[0]];
            transferFunds(token, firstRecipient.addr, remaining);
            totalReceived[firstRecipient.addr] += remaining;
            tokenBalances[firstRecipient.addr][token] += remaining;
        }
        
        totalDistributed += amount;
        emit FundsDistributed(token, amount, conditionId);
    }
    
    /**
     * @notice Find applicable condition based on amount
     * @param amount Amount to check
     * @return uint256 Condition ID
     */
    function findApplicableCondition(uint256 amount) internal view returns (uint256) {
        uint256 bestCondition = type(uint256).max;
        uint256 bestThreshold = 0;
        
        for (uint256 i = 0; i < conditionCount; i++) {
            if (conditions[i].isActive && 
                amount >= conditions[i].threshold && 
                conditions[i].threshold >= bestThreshold) {
                bestCondition = i;
                bestThreshold = conditions[i].threshold;
            }
        }
        
        require(bestCondition != type(uint256).max, "No applicable condition");
        return bestCondition;
    }
    
    /**
     * @notice Transfer funds to recipient
     * @param token Token address (address(0) for ETH)
     * @param recipient Recipient address
     * @param amount Amount to transfer
     */
    function transferFunds(address token, address recipient, uint256 amount) internal {
        if (token == address(0)) {
            (bool success, ) = recipient.call{value: amount}("");
            require(success, "ETH transfer failed");
        } else {
            require(IERC20(token).transfer(recipient, amount), "Token transfer failed");
        }
    }
    
    /**
     * @notice Direct distribution to specific recipient (owner only)
     * @param recipientId Recipient ID
     * @param token Token address
     * @param amount Amount to send
     */
    function directDistribute(
        uint256 recipientId,
        address token,
        uint256 amount
    ) external onlyOwner {
        require(recipients[recipientId].isActive, "Inactive recipient");
        
        address recipient = recipients[recipientId].addr;
        
        if (token == address(0)) {
            require(address(this).balance >= amount, "Insufficient ETH");
        } else {
            require(IERC20(token).balanceOf(address(this)) >= amount, "Insufficient tokens");
        }
        
        transferFunds(token, recipient, amount);
        totalReceived[recipient] += amount;
        tokenBalances[recipient][token] += amount;
        totalDistributed += amount;
        
        emit DirectDistribution(recipient, token, amount);
    }
    
    /**
     * @notice Update recipient status
     * @param recipientId Recipient ID
     * @param percentage New percentage
     * @param isActive Active status
     */
    function updateRecipient(
        uint256 recipientId,
        uint256 percentage,
        bool isActive
    ) external onlyOwner {
        require(recipientId < recipientCount, "Invalid recipient");
        require(percentage <= 10000, "Invalid percentage");
        
        recipients[recipientId].percentage = percentage;
        recipients[recipientId].isActive = isActive;
        
        emit RecipientUpdated(recipientId, percentage, isActive);
    }
    
    /**
     * @notice Update condition status
     * @param conditionId Condition ID
     * @param isActive Active status
     */
    function updateCondition(uint256 conditionId, bool isActive) external onlyOwner {
        require(conditionId < conditionCount, "Invalid condition");
        conditions[conditionId].isActive = isActive;
    }
    
    /**
     * @notice Pause/unpause splitter
     * @param status Pause status
     */
    function setPaused(bool status) external onlyOwner {
        paused = status;
    }
    
    /**
     * @notice Emergency withdraw (owner only)
     * @param token Token address
     */
    function emergencyWithdraw(address token) external onlyOwner {
        uint256 balance;
        
        if (token == address(0)) {
            balance = address(this).balance;
            require(balance > 0, "No ETH to withdraw");
            (bool success, ) = owner.call{value: balance}("");
            require(success, "ETH transfer failed");
        } else {
            balance = IERC20(token).balanceOf(address(this));
            require(balance > 0, "No tokens to withdraw");
            require(IERC20(token).transfer(owner, balance), "Token transfer failed");
        }
        
        emit EmergencyWithdraw(owner, token, balance);
    }
    
    /**
     * @notice Get splitter statistics
     */
    function getStats() external view returns (
        uint256 distributed,
        uint256 recipientsActive,
        uint256 conditionsActive
    ) {
        distributed = totalDistributed;
        
        for (uint256 i = 0; i < recipientCount; i++) {
            if (recipients[i].isActive) recipientsActive++;
        }
        
        for (uint256 i = 0; i < conditionCount; i++) {
            if (conditions[i].isActive) conditionsActive++;
        }
    }
    
    // IADO interface implementation
    function execute(bytes calldata data) external override returns (bytes memory) {
        // Decode and execute ADO-specific operations
        (string memory operation, bytes memory params) = abi.decode(data, (string, bytes));
        
        if (keccak256(bytes(operation)) == keccak256("distribute")) {
            (address token, uint256 amount) = abi.decode(params, (address, uint256));
            // Implementation would call distribute function
            return abi.encode(true);
        }
        
        revert("Unknown operation");
    }
    
    function getType() external pure override returns (string memory) {
        return "ConditionalSplitterADO";
    }
    
    function getVersion() external pure override returns (string memory) {
        return "1.0.0";
    }
    
    // Receive ETH
    receive() external payable {}
}
