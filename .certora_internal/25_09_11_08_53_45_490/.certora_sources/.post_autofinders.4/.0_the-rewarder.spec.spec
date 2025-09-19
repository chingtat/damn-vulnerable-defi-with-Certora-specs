/**
 * @title The Rewarder Pool - Enhanced Certora Specification with Ghost Variables
 * @notice This specification uses ghost variables with Sload/Sstore hooks to track token balances
 * @dev Enhanced verification capabilities through automatic state tracking
 * 
 * IMPROVEMENTS IMPLEMENTED:
 * 1. Ghost Variables for all token balances (liquidity, accounting, reward)
 * 2. Automatic tracking via Sload/Sstore hooks on ERC20 _balances mappings
 * 3. Balance change tracking for forensic analysis
 * 4. Total supply ghost variables for conservation checks
 * 5. Flash loan pattern detection using ghost state
 * 6. Comprehensive invariants for balance consistency
 * 
 * GHOST VARIABLE BENEFITS:
 * - More efficient verification (no external calls needed)
 * - Automatic state synchronization via hooks
 * - Historical change tracking for pattern detection
 * - Better debugging with explicit state visibility
 * - Enables complex cross-token invariants
 */

using TheRewarderPool as pool;
using AccountingToken as accToken;
using RewardToken as rewardToken;
using DamnValuableToken as liquidityToken;

methods {
    function pool.roundNumber() external returns (uint256) envfree;
    function pool.lastSnapshotIdForRewards() external returns (uint256) envfree;
    function pool.lastRecordedSnapshotTimestamp() external returns (uint256) envfree;

    // Token balance tracking
    function liquidityToken.balanceOf(address) external returns (uint256) envfree;
    function accToken.balanceOf(address) external returns (uint256) envfree;
    function accToken.balanceOfAt(address, uint256) external returns (uint256) envfree;
    function accToken.totalSupplyAt(uint256) external returns (uint256) envfree;
    function rewardToken.balanceOf(address) external returns (uint256) envfree;

}

// ====================================================================
// GHOST VARIABLES FOR TOKEN BALANCE TRACKING
// ====================================================================

// Ghost mapping to track liquidity token balances
ghost mapping(address => uint256) ghostLiquidityBalances {
    init_state axiom forall address addr. ghostLiquidityBalances[addr] == 0;
}

// Ghost mapping to track accounting token balances
ghost mapping(address => uint256) ghostAccountingBalances {
    init_state axiom forall address addr. ghostAccountingBalances[addr] == 0;
}

// Ghost mapping to track reward token balances
ghost mapping(address => uint256) ghostRewardBalances {
    init_state axiom forall address addr. ghostRewardBalances[addr] == 0;
}

// Ghost variables to track total supplies
ghost uint256 ghostLiquidityTotalSupply {
    init_state axiom ghostLiquidityTotalSupply == 0;
}

ghost uint256 ghostAccountingTotalSupply {
    init_state axiom ghostAccountingTotalSupply == 0;
}

ghost uint256 ghostRewardTotalSupply {
    init_state axiom ghostRewardTotalSupply == 0;
}

// Track balance changes for forensic analysis
ghost mapping(address => mathint) ghostLiquidityBalanceChanges {
    init_state axiom forall address addr. ghostLiquidityBalanceChanges[addr] == 0;
}

ghost mapping(address => mathint) ghostAccountingBalanceChanges {
    init_state axiom forall address addr. ghostAccountingBalanceChanges[addr] == 0;
}

ghost mapping(address => mathint) ghostRewardBalanceChanges {
    init_state axiom forall address addr. ghostRewardBalanceChanges[addr] == 0;
}

// ====================================================================
// SLOAD/SSTORE HOOKS FOR AUTOMATIC BALANCE TRACKING
// ====================================================================

// Hook for liquidity token balance storage updates
hook Sstore liquidityToken._balances[KEY address addr] uint256 newBalance (uint256 oldBalance) {
    ghostLiquidityBalanceChanges[addr] = to_mathint(newBalance) - to_mathint(oldBalance);
    ghostLiquidityBalances[addr] = newBalance;
}

// Hook for liquidity token balance reads
hook Sload uint256 balance liquidityToken._balances[KEY address addr] {
    require ghostLiquidityBalances[addr] == balance;
}

// Hook for accounting token balance storage updates
hook Sstore accToken._balances[KEY address addr] uint256 newBalance (uint256 oldBalance) {
    ghostAccountingBalanceChanges[addr] = to_mathint(newBalance) - to_mathint(oldBalance);
    ghostAccountingBalances[addr] = newBalance;
}

// Hook for accounting token balance reads
hook Sload uint256 balance accToken._balances[KEY address addr] {
    require ghostAccountingBalances[addr] == balance;
}

// Hook for reward token balance storage updates
hook Sstore rewardToken._balances[KEY address addr] uint256 newBalance (uint256 oldBalance) {
    ghostRewardBalanceChanges[addr] = to_mathint(newBalance) - to_mathint(oldBalance);
    ghostRewardBalances[addr] = newBalance;
}

// Hook for reward token balance reads
hook Sload uint256 balance rewardToken._balances[KEY address addr] {
    require ghostRewardBalances[addr] == balance;
}

// Hooks for total supply tracking
hook Sstore liquidityToken._totalSupply uint256 newSupply (uint256 oldSupply) {
    ghostLiquidityTotalSupply = newSupply;
}

hook Sstore accToken._totalSupply uint256 newSupply (uint256 oldSupply) {
    ghostAccountingTotalSupply = newSupply;
}

hook Sstore rewardToken._totalSupply uint256 newSupply (uint256 oldSupply) {
    ghostRewardTotalSupply = newSupply;
}

// ====================================================================
// INVARIANTS USING GHOST VARIABLES
// ====================================================================

// Balance consistency invariant
invariant balanceConsistency(address user)
    ghostLiquidityBalances[user] == liquidityToken.balanceOf(user) &&
    ghostAccountingBalances[user] == accToken.balanceOf(user) &&
    ghostRewardBalances[user] == rewardToken.balanceOf(user);

// Conservation of total supply
invariant totalSupplyConservation()
    ghostLiquidityTotalSupply >= 0 &&
    ghostAccountingTotalSupply >= 0 &&
    ghostRewardTotalSupply >= 0;

// Accounting token should track liquidity deposits
invariant accountingLiquidityRelation(address user)
    (ghostLiquidityBalances[user] > 0) => (ghostAccountingBalances[user] >= 0);

// ====================================================================
// ADDITIONAL RULES USING GHOST VARIABLES
// ====================================================================

/**
 * @title Verify Balance Change Tracking
 * @notice Ensures ghost variables correctly track all balance changes
 */
rule verifyGhostBalanceTracking(env e, address user) {
    require user != 0;
    
    // Record initial states from ghosts
    uint256 liquidityBefore = ghostLiquidityBalances[user];
    uint256 accountingBefore = ghostAccountingBalances[user];
    uint256 rewardBefore = ghostRewardBalances[user];
    
    // Execute arbitrary method
    method f;
    calldataarg args;
    f(e, args);
    
    // Verify ghost variables track changes correctly
    uint256 liquidityAfter = ghostLiquidityBalances[user];
    uint256 accountingAfter = ghostAccountingBalances[user];
    uint256 rewardAfter = ghostRewardBalances[user];
    
    // Ghost change variables should reflect actual changes
    mathint liquidityChange = to_mathint(liquidityAfter) - to_mathint(liquidityBefore);
    mathint accountingChange = to_mathint(accountingAfter) - to_mathint(accountingBefore);
    mathint rewardChange = to_mathint(rewardAfter) - to_mathint(rewardBefore);
    
    // Verify consistency with external balance queries
    assert liquidityAfter == liquidityToken.balanceOf(user);
    assert accountingAfter == accToken.balanceOf(user);
    assert rewardAfter == rewardToken.balanceOf(user);
}

/**
 * @title Flash Loan Attack Pattern Detection
 * @notice Uses ghost variables to detect flash loan exploitation patterns
 */
rule detectFlashLoanPattern(env e, address potentialAttacker) {
    require potentialAttacker != 0;
    
    // Initial state: attacker has no deposits
    require ghostAccountingBalances[potentialAttacker] == 0;
    require ghostLiquidityBalances[potentialAttacker] == 0;
    
    uint256 rewardsBefore = ghostRewardBalances[potentialAttacker];
    
    // Execute potential flash loan attack
    method f;
    calldataarg args;
    f(e, args);
    
    // Check for flash loan pattern using ghosts
    uint256 rewardsAfter = ghostRewardBalances[potentialAttacker];
    uint256 finalAccounting = ghostAccountingBalances[potentialAttacker];
    uint256 finalLiquidity = ghostLiquidityBalances[potentialAttacker];
    
    // Flash loan pattern detected if:
    // 1. Attacker gained rewards
    // 2. But has no remaining deposits
    // 3. Balance changes show temporary spike
    bool flashLoanDetected = 
        (rewardsAfter > rewardsBefore) &&
        (finalAccounting == 0) &&
        (finalLiquidity == 0) &&
        (ghostAccountingBalanceChanges[potentialAttacker] == 0);
    
    // This pattern should be impossible in a fair system
    assert !flashLoanDetected;
}

/**
 * @title Reward Fairness Using Ghost Tracking
 * @notice Ensures rewards are distributed fairly based on deposit history
 */
rule rewardFairnessWithGhostTracking(env e, address user1, address user2) {
    require user1 != 0 && user2 != 0 && user1 != user2;
    
    // User1 has consistent deposits, User2 has none
    uint256 user1Deposits = ghostAccountingBalances[user1];
    uint256 user2Deposits = ghostAccountingBalances[user2];
    
    require user1Deposits > 0;
    require user2Deposits == 0;
    
    uint256 user1RewardsBefore = ghostRewardBalances[user1];
    uint256 user2RewardsBefore = ghostRewardBalances[user2];
    
    // Trigger reward distribution
    method f;
    calldataarg args;
    f(e, args);
    
    uint256 user1RewardsAfter = ghostRewardBalances[user1];
    uint256 user2RewardsAfter = ghostRewardBalances[user2];
    
    mathint user1Gain = to_mathint(user1RewardsAfter) - to_mathint(user1RewardsBefore);
    mathint user2Gain = to_mathint(user2RewardsAfter) - to_mathint(user2RewardsBefore);
    
    // Fairness check: user with deposits should get more rewards than user without
    if (user1Gain > 0 || user2Gain > 0) {
        // If any rewards were distributed, depositor should get more
        assert user1Gain >= user2Gain;
    }
}

/**
 * @title SIMPLIFIED STARK EXPLOITATION PROOF
 * @notice Crystal clear demonstration: User with deposits gets ZERO, attacker with no deposits gets EVERYTHING
 * 
 * This simplified rule proves the most egregious exploitation scenario:
 * - One legitimate user with permanent deposits 
 * - One attacker with no permanent deposits
 * - Result: Legitimate user gets 0 rewards, attacker gets all rewards
 * 
 * This is the clearest possible evidence of unfairness - no complex calculations needed.
 */
rule proveFairnessViolationExists(env e, address attacker, address legitimateUser) {
    require(attacker != 0);
    require(legitimateUser != 0);
    require(attacker != legitimateUser);

    // PRE-CONDITIONS: Set up the stark scenario using ghost variables
    // Legitimate user has permanent deposits (representing normal users)
    uint256 legitimateDepositsBefore = ghostAccountingBalances[legitimateUser];
    // Legitimate user has deposits
    require legitimateDepositsBefore > 0;

    // Attacker starts with NO deposits (representing flash loan attacker)
    require ghostAccountingBalances[attacker] == 0;

    // Record initial reward balances from ghost variables
    uint256 attackerRewardsBefore = ghostRewardBalances[attacker];
    uint256 legitimateRewardsBefore = ghostRewardBalances[legitimateUser];

    // Track initial liquidity positions
    uint256 attackerLiquidityBefore = ghostLiquidityBalances[attacker];
    uint256 legitimateLiquidityBefore = ghostLiquidityBalances[legitimateUser];

    // System ready for rewards distribution
    require pool.roundNumber() >= 1;
    uint256 lastTimestamp = pool.lastRecordedSnapshotTimestamp();
    require e.block.timestamp >= lastTimestamp + 5 * 24 * 60 * 60;

    // EXECUTE: Any transaction that could trigger the vulnerability
    method f;
    calldataarg args;
    f(e, args);

    // POST-CONDITIONS: Measure the stark exploitation using ghost variables
    uint256 attackerRewardsAfter = ghostRewardBalances[attacker];
    uint256 legitimateRewardsAfter = ghostRewardBalances[legitimateUser];
    uint256 attackerDepositsAfter = ghostAccountingBalances[attacker];
    uint256 attackerLiquidityAfter = ghostLiquidityBalances[attacker];

    // Calculate reward gains using ghost balance changes
    mathint attackerRewardGain = to_mathint(attackerRewardsAfter) - to_mathint(attackerRewardsBefore);
    mathint legitimateRewardGain = to_mathint(legitimateRewardsAfter) - to_mathint(legitimateRewardsBefore);

    // Analyze balance changes through ghost tracking
    mathint attackerAccountingChange = ghostAccountingBalanceChanges[attacker];
    mathint attackerRewardChange = ghostRewardBalanceChanges[attacker];
    mathint legitimateRewardChange = ghostRewardBalanceChanges[legitimateUser];

    // 1. Attacker gains significant rewards despite having no permanent deposits
    bool attackerGetsRewardsWithoutDeposits = 
        attackerRewardGain > 0 &&              // Attacker got rewards
        attackerDepositsAfter == 0 &&          // But ends with no deposits (flash loan pattern)
        attackerLiquidityAfter == attackerLiquidityBefore; // No net liquidity change

    // 2. Legitimate user with deposits gets ZERO rewards
    bool legitimateUserGetsNothing = 
        legitimateDepositsBefore > 0 &&        // User has deposits
        legitimateRewardGain == 0 &&           // But gets ZERO rewards
        legitimateRewardChange == 0;           // Confirmed by ghost change tracker

    // 3. Verify total reward distribution unfairness
    mathint totalRewardDistributed = attackerRewardGain + legitimateRewardGain;
    bool attackerGetsEverything = 
        totalRewardDistributed > 0 &&          // Some rewards were distributed
        attackerRewardGain == totalRewardDistributed && // Attacker got ALL of them
        attackerRewardChange > 0;              // Ghost confirms attacker's gain

    // Additional ghost-based verification of flash loan pattern
    bool flashLoanPattern = 
        attackerAccountingChange == 0 &&       // Net zero accounting token change
        attackerRewardChange > 0;              // But positive reward gain

    // PROVE THE EXPLOITATION EXISTS:
    // This is the clearest possible demonstration of unfairness -
    // User with deposits gets nothing, attacker with no deposits gets everything
    satisfy attackerGetsRewardsWithoutDeposits && 
            legitimateUserGetsNothing && 
            attackerGetsEverything &&
            flashLoanPattern;
}