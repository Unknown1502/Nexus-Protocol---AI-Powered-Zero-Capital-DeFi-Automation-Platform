// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "./interfaces/IADO.sol";
import "./interfaces/IERC20.sol";

/**
 * @title MerkleAirdropADO
 * @notice Andromeda ADO for merkle tree based token airdrops with advanced features
 * @dev Implements efficient token distribution using merkle proofs
 */
contract MerkleAirdropADO is IADO {
    // State variables
    bytes32 public merkleRoot;
    IERC20 public token;
    address public owner;
    uint256 public totalClaimed;
    uint256 public claimDeadline;
    bool public paused;
    
    // Claim tracking
    mapping(address => bool) public hasClaimed;
    mapping(address => uint256) public claimedAmount;
    
    // Events
    event AirdropCreated(address indexed token, bytes32 merkleRoot, uint256 deadline);
    event TokensClaimed(address indexed claimant, uint256 amount);
    event MerkleRootUpdated(bytes32 oldRoot, bytes32 newRoot);
    event EmergencyWithdraw(address indexed owner, uint256 amount);
    event AirdropPaused(bool status);
    
    // Modifiers
    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner");
        _;
    }
    
    modifier notPaused() {
        require(!paused, "Airdrop paused");
        _;
    }
    
    /**
     * @notice Initialize the airdrop ADO
     * @param _token Token to be distributed
     * @param _merkleRoot Merkle root of the distribution tree
     * @param _duration Duration of the airdrop in seconds
     */
    constructor(
        address _token,
        bytes32 _merkleRoot,
        uint256 _duration
    ) {
        require(_token != address(0), "Invalid token");
        require(_merkleRoot != bytes32(0), "Invalid merkle root");
        require(_duration > 0, "Invalid duration");
        
        token = IERC20(_token);
        merkleRoot = _merkleRoot;
        owner = msg.sender;
        claimDeadline = block.timestamp + _duration;
        
        emit AirdropCreated(_token, _merkleRoot, claimDeadline);
    }
    
    /**
     * @notice Claim tokens from the airdrop
     * @param amount Amount of tokens to claim
     * @param merkleProof Merkle proof for verification
     */
    function claim(
        uint256 amount,
        bytes32[] calldata merkleProof
    ) external notPaused beforeDeadline {
        require(!hasClaimed[msg.sender], "Already claimed");
        require(amount > 0, "Invalid amount");
        
        // Verify merkle proof
        bytes32 leaf = keccak256(abi.encodePacked(msg.sender, amount));
        require(verifyMerkleProof(merkleProof, merkleRoot, leaf), "Invalid proof");
        
        // Mark as claimed
        hasClaimed[msg.sender] = true;
        claimedAmount[msg.sender] = amount;
        totalClaimed += amount;
        
        // Transfer tokens
        require(token.transfer(msg.sender, amount), "Transfer failed");
        
        emit TokensClaimed(msg.sender, amount);
    }
    
    /**
     * @notice Verify merkle proof
     * @param proof Merkle proof
     * @param root Merkle root
     * @param leaf Leaf node
     * @return bool True if proof is valid
     */
    function verifyMerkleProof(
        bytes32[] memory proof,
        bytes32 root,
        bytes32 leaf
    ) internal pure returns (bool) {
        bytes32 computedHash = leaf;
        
        for (uint256 i = 0; i < proof.length; i++) {
            bytes32 proofElement = proof[i];
            
            if (computedHash <= proofElement) {
                computedHash = keccak256(abi.encodePacked(computedHash, proofElement));
            } else {
                computedHash = keccak256(abi.encodePacked(proofElement, computedHash));
            }
        }
        
        return computedHash == root;
    }
    
    /**
     * @notice Update merkle root (owner only)
     * @param newRoot New merkle root
     */
    function updateMerkleRoot(bytes32 newRoot) external onlyOwner {
        require(newRoot != bytes32(0), "Invalid root");
        bytes32 oldRoot = merkleRoot;
        merkleRoot = newRoot;
        emit MerkleRootUpdated(oldRoot, newRoot);
    }
    
    /**
     * @notice Emergency withdraw unclaimed tokens after deadline (owner only)
     */
    function emergencyWithdraw() external onlyOwner {
        require(block.timestamp > claimDeadline, "Deadline not reached");
        
        uint256 balance = token.balanceOf(address(this));
        require(balance > 0, "No tokens to withdraw");
        
        require(token.transfer(owner, balance), "Transfer failed");
        emit EmergencyWithdraw(owner, balance);
    }
    
    /**
     * @notice Get airdrop statistics
     * @return Total claimed, remaining balance, time until deadline
     */
    function getStats() external view returns (
        uint256 claimed,
        uint256 remaining,
        uint256 timeLeft
    ) {
        claimed = totalClaimed;
        remaining = token.balanceOf(address(this));
        timeLeft = claimDeadline > block.timestamp ? 
            claimDeadline - block.timestamp : 0;
    }
    
    // IADO interface implementation
    function execute(bytes calldata data) external override returns (bytes memory) {
        // Decode and execute ADO-specific operations
        (string memory operation, bytes memory params) = abi.decode(data, (string, bytes));
        
        if (keccak256(bytes(operation)) == keccak256("claim")) {
            (uint256 amount, bytes32[] memory proof) = abi.decode(params, (uint256, bytes32[]));
            // Implementation would call claim function
            return abi.encode(true);
        }
        
        revert("Unknown operation");
    }
    
    function getType() external pure override returns (string memory) {
        return "MerkleAirdropADO";
    }
    
    function getVersion() external pure override returns (string memory) {
        return "1.0.0";
    }
    
    // Receive ETH
    receive() external payable {}
}
