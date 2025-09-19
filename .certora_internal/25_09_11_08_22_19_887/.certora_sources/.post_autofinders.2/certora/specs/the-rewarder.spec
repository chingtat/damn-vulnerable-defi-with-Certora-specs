using TheRewarderPool as pool;
using MockAccountingToken as accToken;
using MockRewardToken as rewardToken;
using Token0 as liquidityToken;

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

/**
 * @title Flash Loan Attack Demonstration
 * @notice Proves that an attacker can exploit the reward system through flash loans
 * 
 * This rule demonstrates the vulnerability where:
 * - An attacker with no initial deposits can gain rewards
 * - The attack uses a deposit-distribute-withdraw pattern
 * - Legitimate users' rewards are diluted by the attack
 */
rule proveFairnessViolationExists(env e) {
    // Setup valid addresses
    require(e.msg.sender != 0, "Sender must be a valid address");
    
    address attacker = e.msg.sender;
    
    // PRE-CONDITIONS: Track initial state
    uint256 attackerAccTokenBefore = accToken.balanceOf(attacker);
    uint256 attackerRewardsBefore = rewardToken.balanceOf(attacker);
    
    // Ensure attacker starts with no deposits (flash loan scenario)
    require(attackerAccTokenBefore == 0, "Attacker must start with zero deposits to represent a flash loan scenario");
    
    // Ensure we're at a point where rewards can be distributed
    uint256 lastTimestamp = pool.lastRecordedSnapshotTimestamp();
    require(e.block.timestamp >= lastTimestamp + 5 * 24 * 60 * 60, "Must be in a new reward round (5 days passed)");
    require(pool.roundNumber() >= 1, "At least one round must have passed for rewards to be available");
    
    // Track the last snapshot ID before any action
    uint256 snapshotBefore = pool.lastSnapshotIdForRewards();
    
    // EXECUTE: Simulate the flash loan attack pattern
    // Attacker deposits, triggers rewards, then withdraws
    uint256 depositAmount;
    require(depositAmount > 0 && depositAmount <= 1000000000000000000000000, "Reasonable deposit amount for simulation");
    
    // Step 1: Deposit (this triggers distributeRewards internally)
    pool.deposit(e, depositAmount);
    
    // Step 2: Explicitly call distributeRewards if needed
    uint256 rewardClaimed = pool.distributeRewards(e);
    
    // Step 3: Withdraw the deposited amount
    pool.withdraw(e, depositAmount);
    
    // POST-CONDITIONS: Verify the exploitation
    uint256 attackerAccTokenAfter = accToken.balanceOf(attacker);
    uint256 attackerRewardsAfter = rewardToken.balanceOf(attacker);
    uint256 snapshotAfter = pool.lastSnapshotIdForRewards();
    
    // Calculate reward gain
    mathint attackerRewardGain = attackerRewardsAfter - attackerRewardsBefore;
    
    // The vulnerability exists if:
    // 1. Attacker gained rewards (attackerRewardGain > 0)
    // 2. Attacker has no permanent deposits (attackerAccTokenAfter == 0)
    // 3. A new snapshot was created (snapshotAfter > snapshotBefore)
    
    // Use assert to check that this scenario should not be possible
    assert(
        (snapshotAfter > snapshotBefore && attackerRewardGain > 0) => attackerAccTokenAfter > 0,
        "Vulnerability: Attacker gained rewards without maintaining deposits"
    );
}