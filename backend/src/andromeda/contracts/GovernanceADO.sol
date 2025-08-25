// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "./interfaces/IADO.sol";
import "./interfaces/IERC20.sol";

/**
 * @title GovernanceADO
 * @notice Andromeda ADO for governance and voting mechanisms
 * @dev Implements voting and proposal management for the Nexus Protocol
 */
contract GovernanceADO is IADO {
    // State variables
    address public owner;
    uint256 public proposalCount;
    uint256 public votingPeriod;
    bool public paused;

    struct Proposal {
        uint256 id;
        string description;
        uint256 votesFor;
        uint256 votesAgainst;
        uint256 endTime;
        bool executed;
        mapping(address => bool) hasVoted;
    }

    mapping(uint256 => Proposal) public proposals;

    // Events
    event ProposalCreated(uint256 indexed id, string description, uint256 endTime);
    event Voted(uint256 indexed proposalId, address indexed voter, bool support);
    event ProposalExecuted(uint256 indexed id);

    // Modifiers
    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner");
        _;
    }

    modifier notPaused() {
        require(!paused, "Governance is paused");
        _;
    }

    /**
     * @notice Initialize the Governance ADO
     * @param _votingPeriod Duration of voting in seconds
     */
    constructor(uint256 _votingPeriod) {
        require(_votingPeriod > 0, "Invalid voting period");
        owner = msg.sender;
        votingPeriod = _votingPeriod;
    }

    /**
     * @notice Create a new proposal
     * @param description Description of the proposal
     */
    function createProposal(string calldata description) external onlyOwner notPaused {
        uint256 proposalId = proposalCount++;
        Proposal storage newProposal = proposals[proposalId];
        newProposal.id = proposalId;
        newProposal.description = description;
        newProposal.endTime = block.timestamp + votingPeriod;
        
        emit ProposalCreated(proposalId, description, newProposal.endTime);
    }

    /**
     * @notice Vote on a proposal
     * @param proposalId ID of the proposal
     * @param support True for support, false for against
     */
    function vote(uint256 proposalId, bool support) external notPaused {
        Proposal storage proposal = proposals[proposalId];
        require(block.timestamp < proposal.endTime, "Voting period has ended");
        require(!proposal.hasVoted[msg.sender], "Already voted");

        proposal.hasVoted[msg.sender] = true;

        if (support) {
            proposal.votesFor++;
        } else {
            proposal.votesAgainst++;
        }

        emit Voted(proposalId, msg.sender, support);
    }

    /**
     * @notice Execute a proposal if voting period has ended
     * @param proposalId ID of the proposal
     */
    function executeProposal(uint256 proposalId) external onlyOwner notPaused {
        Proposal storage proposal = proposals[proposalId];
        require(block.timestamp >= proposal.endTime, "Voting period not ended");
        require(!proposal.executed, "Proposal already executed");

        proposal.executed = true;

        // Logic to execute the proposal (e.g., changing parameters, etc.)
        // This can be customized based on the proposal's description

        emit ProposalExecuted(proposalId);
    }

    /**
     * @notice Pause/unpause governance
     * @param status Pause status
     */
    function setPaused(bool status) external onlyOwner {
        paused = status;
    }

    /**
     * @notice Get proposal details
     * @param proposalId ID of the proposal
     * @return Proposal details
     */
    function getProposal(uint256 proposalId) external view returns (
        string memory description,
        uint256 votesFor,
        uint256 votesAgainst,
        uint256 endTime,
        bool executed
    ) {
        Proposal storage proposal = proposals[proposalId];
        return (
            proposal.description,
            proposal.votesFor,
            proposal.votesAgainst,
            proposal.endTime,
            proposal.executed
        );
    }

    // IADO interface implementation
    function execute(bytes calldata data) external override returns (bytes memory) {
        // Decode and execute ADO-specific operations
        (string memory operation, bytes memory params) = abi.decode(data, (string, bytes));
        
        if (keccak256(bytes(operation)) == keccak256("vote")) {
            (uint256 proposalId, bool support) = abi.decode(params, (uint256, bool));
            // Implementation would call vote function
            return abi.encode(true);
        }
        
        revert("Unknown operation");
    }
    
    function getType() external pure override returns (string memory) {
        return "GovernanceADO";
    }
    
    function getVersion() external pure override returns (string memory) {
        return "1.0.0";
    }
    
    // Receive ETH
    receive() external payable {}
}
