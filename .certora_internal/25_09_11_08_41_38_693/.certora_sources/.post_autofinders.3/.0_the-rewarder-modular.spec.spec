using TheRewarderPool as rewarderPool;
using FlashLoanerPool as flashLoanPool;
using AccountingToken as accToken;
using RewardToken as rewardToken;
using DamnValuableToken as liquidityToken;

methods {
    // Core methods for tracking exploitation
    function rewarderPool.deposit(uint256) external;
    function rewarderPool.withdraw(uint256) external;
    function rewarderPool.distributeRewards() external returns (uint256);
    function rewarderPool.roundNumber() external returns (uint256) envfree;
    function rewarderPool.lastSnapshotIdForRewards() external returns (uint256) envfree;
    function rewarderPool.lastRecordedSnapshotTimestamp() external returns (uint256) envfree;
    
    // Token balance tracking
    function liquidityToken.balanceOf(address) external returns (uint256) envfree;
    function accToken.balanceOf(address) external returns (uint256) envfree;
    function accToken.balanceOfAt(address, uint256) external returns (uint256) envfree;
    function accToken.totalSupplyAt(uint256) external returns (uint256) envfree;
    function rewardToken.balanceOf(address) external returns (uint256) envfree;
    
    // Flash loan methods
    function flashLoanPool.flashLoan(uint256) external;
}

// ============================================================================
// HELPER DEFINITIONS AND GHOST VARIABLES
// ============================================================================

// Ghost variable to track if rewards were distributed in current transaction
ghost bool rewardsDistributed;

// Ghost variable to track flash loan activity
ghost mapping(address => bool) inFlashLoan;

// Ghost variable to track total rewards distributed
ghost uint256 totalRewardsDistributed;

// Hook to detect flash loan entry
hook Sstore flashLoanPool._flashLoanInProgress bool newValue {
    // Track flash loan state without using msg.sender
    // For simplicity, we'll track globally
    havoc inFlashLoan assuming forall address a. inFlashLoan[a] == newValue;
}

// Hook to detect reward distribution
hook Sstore rewarderPool._lastRecordedSnapshotTimestamp uint256 newTimestamp (uint256 oldTimestamp) {
    if (newTimestamp > oldTimestamp) {
        rewardsDistributed = true;
        totalRewardsDistributed = totalRewardsDistributed + 100 * 10^18; // Assuming 100 tokens per round
    }
}

// ============================================================================
// INVARIANTS - Basic system properties that should always hold
// ============================================================================

/**
 * @title Invariant: Accounting Token Conservation
 * @notice The total supply of accounting tokens equals sum of all balances
 */
invariant accountingTokenConservation()
    accToken.totalSupply() == sumOfAccountingBalances()
    {
        preserved {
            requireInvariant depositWithdrawSymmetry();
        }
    }

/**
 * @title Invariant: Deposit-Withdraw Symmetry
 * @notice Deposits and withdrawals should maintain proper accounting
 */
invariant depositWithdrawSymmetry()
    forall address user. forall uint256 amount.
        (accToken.balanceOf(user) >= amount) => 
        (accToken.balanceOf(user) == accToken.balanceOfAt(user, accToken.currentSnapshotId()));

// ============================================================================
// MODULAR RULES - Each testing a specific aspect of the vulnerability
// ============================================================================

/**
 * @title Rule 1: Flash Loan Reward Extraction
 * @notice Proves that an attacker can extract rewards using flash loans without permanent deposits
 * @dev This rule focuses ONLY on the flash loan exploitation pattern
 */
rule flashLoanRewardExtraction(env e, address attacker) {
    // Initial state: attacker has no deposits
    require accToken.balanceOf(attacker) == 0;
    
    // System is ready for reward distribution
    require rewarderPool.roundNumber() >= 1;
    uint256 lastTimestamp = rewarderPool.lastRecordedSnapshotTimestamp();
    require e.block.timestamp >= lastTimestamp + 5 * 24 * 60 * 60;
    
    // Record initial reward balance
    uint256 attackerRewardsBefore = rewardToken.balanceOf(attacker);
    
    // Execute flash loan operation
    uint256 loanAmount = 1000000 * 10^18; // Large flash loan
    flashLoanPool.flashLoan(e, loanAmount);
    
    // Check post-conditions
    uint256 attackerRewardsAfter = rewardToken.balanceOf(attacker);
    uint256 attackerDepositsAfter = accToken.balanceOf(attacker);
    
    // Verify flash loan exploitation pattern
    bool flashLoanExploitSuccessful = 
        (attackerRewardsAfter > attackerRewardsBefore) &&  // Got rewards
        (attackerDepositsAfter == 0) &&                     // No permanent deposits
        inFlashLoan[attacker];                              // Used flash loan
    
    assert !flashLoanExploitSuccessful, "Flash loan allows reward extraction without deposits";
}

/**
 * @title Rule 2: Legitimate User Deprivation
 * @notice Proves that legitimate users with deposits can be deprived of rewards
 * @dev This rule focuses on the victim's perspective
 */
rule legitimateUserDeprivation(env e, address legitimateUser, address attacker) {
    require legitimateUser != attacker;
    
    // Legitimate user has significant deposits
    uint256 userDeposits = accToken.balanceOf(legitimateUser);
    require userDeposits >= 10000 * 10^18; // Significant deposits
    
    // Attacker has no initial deposits
    require accToken.balanceOf(attacker) == 0;
    
    // System ready for rewards
    require rewarderPool.roundNumber() >= 1;
    uint256 lastTimestamp = rewarderPool.lastRecordedSnapshotTimestamp();
    require e.block.timestamp >= lastTimestamp + 5 * 24 * 60 * 60;
    
    // Record initial states
    uint256 userRewardsBefore = rewardToken.balanceOf(legitimateUser);
    
    // Execute any transaction (could be attacker's flash loan)
    method f;
    calldataarg args;
    f(e, args);
    
    // Check if rewards were distributed
    uint256 userRewardsAfter = rewardToken.balanceOf(legitimateUser);
    uint256 attackerRewardsAfter = rewardToken.balanceOf(attacker);
    
    // Check if user was deprived despite having deposits
    bool userDeprived = 
        rewardsDistributed &&                               // Rewards were distributed
        (userRewardsAfter == userRewardsBefore) &&         // User got nothing
        (attackerRewardsAfter > 0) &&                      // Attacker got rewards
        (userDeposits > 0);                                // User had deposits
    
    assert !userDeprived, "Legitimate users can be deprived of rewards";
}

/**
 * @title Rule 3: Reward Monopolization
 * @notice Proves that a single attacker can monopolize all rewards
 * @dev This rule focuses on the monopolization aspect
 */
rule rewardMonopolization(env e, address attacker) {
    // Attacker starts with no deposits
    require accToken.balanceOf(attacker) == 0;
    
    // At least one other user has deposits
    address otherUser;
    require otherUser != attacker;
    require accToken.balanceOf(otherUser) > 0;
    
    // System ready for rewards
    require rewarderPool.roundNumber() >= 1;
    uint256 lastTimestamp = rewarderPool.lastRecordedSnapshotTimestamp();
    require e.block.timestamp >= lastTimestamp + 5 * 24 * 60 * 60;
    
    // Record initial states
    uint256 attackerRewardsBefore = rewardToken.balanceOf(attacker);
    uint256 totalRewardsBefore = rewardToken.totalSupply();
    
    // Execute attack
    method f;
    calldataarg args;
    f(e, args);
    
    // Measure monopolization
    uint256 attackerRewardsAfter = rewardToken.balanceOf(attacker);
    uint256 totalRewardsAfter = rewardToken.totalSupply();
    uint256 rewardsDistributedAmount = totalRewardsAfter - totalRewardsBefore;
    uint256 attackerGained = attackerRewardsAfter - attackerRewardsBefore;
    
    // Check monopolization conditions
    bool monopolized = 
        (rewardsDistributedAmount > 0) &&                        // Rewards were distributed
        (attackerGained == rewardsDistributedAmount) &&          // Attacker got ALL rewards
        (accToken.balanceOf(attacker) == 0);               // Without permanent deposits
    
    assert !monopolized, "Single attacker can monopolize all rewards";
}

/**
 * @title Rule 4: Snapshot Manipulation
 * @notice Verifies that snapshot timing can be manipulated for unfair advantage
 * @dev This rule focuses on the snapshot mechanism vulnerability
 */
rule snapshotManipulation(env e, address attacker) {
    // Initial state
    require accToken.balanceOf(attacker) == 0;
    
    // Get current snapshot ID before action
    uint256 snapshotBefore = accToken.currentSnapshotId();
    
    // Attacker performs deposit-withdraw in same transaction
    uint256 depositAmount = 1000000 * 10^18;
    rewarderPool.deposit(e, depositAmount);
    
    // Check snapshot state
    uint256 snapshotAfterDeposit = accToken.currentSnapshotId();
    uint256 attackerBalanceAtSnapshot = accToken.balanceOfAt(attacker, snapshotAfterDeposit);
    
    // Withdraw immediately
    rewarderPool.withdraw(e, depositAmount);
    
    // Final checks
    uint256 finalBalance = accToken.balanceOf(attacker);
    uint256 finalSnapshotBalance = accToken.balanceOfAt(attacker, snapshotAfterDeposit);
    
    // Verify snapshot manipulation
    bool snapshotManipulated = 
        (finalBalance == 0) &&                              // No current balance
        (finalSnapshotBalance > 0) &&                       // But snapshot shows balance
        (snapshotAfterDeposit > snapshotBefore);           // New snapshot was created
    
    assert !snapshotManipulated, "Snapshots can be manipulated for unfair advantage";
}

/**
 * @title Rule 5: Timing Attack Feasibility
 * @notice Proves that precise timing allows reward extraction
 * @dev This rule focuses on the timing aspect of the attack
 */
rule timingAttackFeasibility(env e, address attacker) {
    // Setup
    require accToken.balanceOf(attacker) == 0;
    require rewarderPool.roundNumber() >= 1;
    
    // Critical timing window check
    uint256 lastTimestamp = rewarderPool.lastRecordedSnapshotTimestamp();
    uint256 nextRewardTime = lastTimestamp + 5 * 24 * 60 * 60;
    
    // Attacker times their action precisely
    require e.block.timestamp == nextRewardTime; // Exact timing
    
    // Record state
    uint256 rewardsBefore = rewardToken.balanceOf(attacker);
    
    // Execute timed attack
    uint256 flashAmount = 1000000 * 10^18;
    flashLoanPool.flashLoan(e, flashAmount);
    
    // Verify timing attack success
    uint256 rewardsAfter = rewardToken.balanceOf(attacker);
    bool timingAttackSuccessful = 
        (rewardsAfter > rewardsBefore) &&                   // Got rewards
        (e.block.timestamp == nextRewardTime);              // At precise time
    
    assert !timingAttackSuccessful, "Precise timing enables unfair reward extraction";
}

/**
 * @title Rule 6: Zero Deposit Reward Claim
 * @notice Directly tests if someone with zero permanent deposits can claim rewards
 * @dev Simplified rule focusing on the core unfairness
 */
rule zeroDepositRewardClaim(env e) {
    address user;
    
    // User has absolutely no deposits
    require accToken.balanceOf(user) == 0;
    
    // System has rewards to distribute
    require rewarderPool.roundNumber() >= 1;
    uint256 lastTimestamp = rewarderPool.lastRecordedSnapshotTimestamp();
    require e.block.timestamp >= lastTimestamp + 5 * 24 * 60 * 60;
    
    // User's reward balance before
    uint256 rewardsBefore = rewardToken.balanceOf(user);
    
    // Any method execution
    method f;
    calldataarg args;
    f(e, args);
    
    // Check final state
    uint256 rewardsAfter = rewardToken.balanceOf(user);
    uint256 depositsAfter = accToken.balanceOf(user);
    
    // Core unfairness check
    bool unfairRewardClaim = 
        (rewardsAfter > rewardsBefore) &&                   // Got rewards
        (depositsAfter == 0);                               // Still no deposits
    
    assert !unfairRewardClaim, "Users without deposits should not receive rewards";
}

/**
 * @title Rule 7: Proportional Reward Distribution
 * @notice Verifies that rewards are distributed proportionally to deposits
 * @dev Tests the fairness of the distribution mechanism
 */
rule proportionalRewardDistribution(env e, address user1, address user2) {
    require user1 != user2;
    
    // Users have different deposit amounts
    uint256 deposits1 = accToken.balanceOf(user1);
    uint256 deposits2 = accToken.balanceOf(user2);
    require deposits1 > 0 && deposits2 > 0;
    require deposits1 != deposits2; // Different amounts
    
    // Record initial rewards
    uint256 rewards1Before = rewardToken.balanceOf(user1);
    uint256 rewards2Before = rewardToken.balanceOf(user2);
    
    // Trigger reward distribution
    require rewarderPool.roundNumber() >= 1;
    uint256 lastTimestamp = rewarderPool.lastRecordedSnapshotTimestamp();
    require e.block.timestamp >= lastTimestamp + 5 * 24 * 60 * 60;
    
    rewarderPool.distributeRewards(e);
    
    // Check proportionality
    uint256 rewards1After = rewardToken.balanceOf(user1);
    uint256 rewards2After = rewardToken.balanceOf(user2);
    uint256 gained1 = rewards1After - rewards1Before;
    uint256 gained2 = rewards2After - rewards2Before;
    
    // Verify proportional distribution
    // If user1 has 2x deposits of user2, they should get ~2x rewards
    bool proportionalityViolated = 
        (deposits1 > deposits2 && gained1 < gained2) ||     // More deposits, less rewards
        (deposits1 < deposits2 && gained1 > gained2);       // Less deposits, more rewards
    
    assert !proportionalityViolated, "Rewards must be proportional to deposits";
}

/**
 * @title Rule 8: Combined Attack Vector
 * @notice Tests the complete attack combining all vulnerability aspects
 * @dev This is the original rule but with better debugging output
 */
rule combinedExploitationVector(env e, address attacker, address victim) {
    require attacker != victim;
    
    // Setup: victim has deposits, attacker doesn't
    uint256 victimDeposits = accToken.balanceOf(victim);
    require victimDeposits >= 10000 * 10^18;
    require accToken.balanceOf(attacker) == 0;
    
    // System ready for rewards
    require rewarderPool.roundNumber() >= 1;
    uint256 lastTimestamp = rewarderPool.lastRecordedSnapshotTimestamp();
    require e.block.timestamp >= lastTimestamp + 5 * 24 * 60 * 60;
    
    // Record initial state
    uint256 attackerRewardsBefore = rewardToken.balanceOf(attacker);
    uint256 victimRewardsBefore = rewardToken.balanceOf(victim);
    
    // Execute attack
    method f;
    calldataarg args;
    f(e, args);
    
    // Measure results
    uint256 attackerRewardsAfter = rewardToken.balanceOf(attacker);
    uint256 victimRewardsAfter = rewardToken.balanceOf(victim);
    uint256 attackerDepositsAfter = accToken.balanceOf(attacker);
    
    // Calculate gains
    uint256 attackerGain = attackerRewardsAfter - attackerRewardsBefore;
    uint256 victimGain = victimRewardsAfter - victimRewardsBefore;
    uint256 totalGain = attackerGain + victimGain;
    
    // Combined exploitation conditions
    bool attackerExploited = attackerGain > 0 && attackerDepositsAfter == 0;
    bool victimDeprived = victimGain == 0 && victimDeposits > 0;
    bool attackerMonopolized = totalGain > 0 && attackerGain == totalGain;
    
    // This should fail if any part of the exploitation is possible
    assert !(attackerExploited && victimDeprived && attackerMonopolized),
           "Complete exploitation vector demonstrated";
}

// ============================================================================
// HELPER FUNCTIONS
// ============================================================================

function sumOfAccountingBalances() returns uint256 {
    // This would need to be implemented based on the system's user tracking
    // For simplicity, returning a symbolic value
    uint256 totalSum;
    return totalSum;
}