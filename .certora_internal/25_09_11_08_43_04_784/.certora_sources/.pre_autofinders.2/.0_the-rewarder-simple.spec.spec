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
    function accToken.totalSupply() external returns (uint256) envfree;
    function rewardToken.balanceOf(address) external returns (uint256) envfree;
    function rewardToken.totalSupply() external returns (uint256) envfree;
    
    // Flash loan methods
    function flashLoanPool.flashLoan(uint256) external;
}

// ============================================================================
// BASIC INVARIANTS
// ============================================================================

/**
 * @notice Deposits and withdrawals should maintain proper accounting
 */
invariant depositWithdrawSymmetry()
    forall address user. 
        accToken.balanceOf(user) <= liquidityToken.balanceOf(rewarderPool);

/**
 * @notice Total accounting tokens should match pool's liquidity token balance
 */
invariant totalAccountingMatchesLiquidity()
    accToken.totalSupply() == liquidityToken.balanceOf(rewarderPool);

// ============================================================================
// BASIC RULES
// ============================================================================

/**
 * @title Deposit increases accounting token balance
 * @notice When a user deposits, their accounting token balance increases
 */
rule depositIncreasesAccountingTokens(uint256 amount) {
    env e;
    
    require amount > 0;
    require amount <= liquidityToken.balanceOf(e.msg.sender);
    
    uint256 accBalanceBefore = accToken.balanceOf(e.msg.sender);
    
    rewarderPool.deposit(e, amount);
    
    uint256 accBalanceAfter = accToken.balanceOf(e.msg.sender);
    
    assert accBalanceAfter == accBalanceBefore + amount,
        "Accounting tokens should increase by deposit amount";
}

/**
 * @title Withdraw decreases accounting token balance
 * @notice When a user withdraws, their accounting token balance decreases
 */
rule withdrawDecreasesAccountingTokens(uint256 amount) {
    env e;
    
    require amount > 0;
    require amount <= accToken.balanceOf(e.msg.sender);
    
    uint256 accBalanceBefore = accToken.balanceOf(e.msg.sender);
    
    rewarderPool.withdraw(e, amount);
    
    uint256 accBalanceAfter = accToken.balanceOf(e.msg.sender);
    
    assert accBalanceAfter == accBalanceBefore - amount,
        "Accounting tokens should decrease by withdraw amount";
}

/**
 * @title Rewards distribution is fair
 * @notice Users receive rewards proportional to their deposits
 */
rule rewardsProportionalToDeposits() {
    env e1; env e2;
    address user1; address user2;
    
    require user1 != user2;
    
    uint256 snapshot = rewarderPool.lastSnapshotIdForRewards();
    uint256 balance1 = accToken.balanceOfAt(user1, snapshot);
    uint256 balance2 = accToken.balanceOfAt(user2, snapshot);
    uint256 totalSupply = accToken.totalSupplyAt(snapshot);
    
    require totalSupply > 0;
    require balance1 > 0 && balance2 > 0;
    
    uint256 rewardsBefore1 = rewardToken.balanceOf(user1);
    uint256 rewardsBefore2 = rewardToken.balanceOf(user2);
    
    rewarderPool.distributeRewards(e1);
    rewarderPool.distributeRewards(e2);
    
    uint256 rewardsAfter1 = rewardToken.balanceOf(user1);
    uint256 rewardsAfter2 = rewardToken.balanceOf(user2);
    
    mathint gain1 = rewardsAfter1 - rewardsBefore1;
    mathint gain2 = rewardsAfter2 - rewardsBefore2;
    
    // If they have the same balance, they should get the same rewards
    if (balance1 == balance2) {
        assert gain1 == gain2,
            "Equal deposits should receive equal rewards";
    }
    
    // If one has more balance, they should get more rewards
    if (balance1 > balance2) {
        assert gain1 >= gain2,
            "Higher deposits should receive higher rewards";
    }
}

/**
 * @title Flash loan vulnerability detection
 * @notice Check if flash loans can be used to manipulate rewards
 */
rule flashLoanCannotManipulateRewards() {
    env e;
    address attacker;
    
    // Initial state
    uint256 initialAccBalance = accToken.balanceOf(attacker);
    uint256 initialRewards = rewardToken.balanceOf(attacker);
    
    require initialAccBalance == 0; // Attacker starts with no deposits
    
    // Simulate flash loan attack pattern
    uint256 loanAmount = liquidityToken.balanceOf(flashLoanPool);
    require loanAmount > 0;
    
    // Get snapshot before
    uint256 snapshotBefore = rewarderPool.lastSnapshotIdForRewards();
    
    // Execute flash loan and deposit
    flashLoanPool.flashLoan(e, loanAmount);
    
    // This would be in the callback
    rewarderPool.deposit(e, loanAmount);
    rewarderPool.distributeRewards(e);
    rewarderPool.withdraw(e, loanAmount);
    
    // Check results
    uint256 finalAccBalance = accToken.balanceOf(attacker);
    uint256 finalRewards = rewardToken.balanceOf(attacker);
    
    mathint rewardGain = finalRewards - initialRewards;
    
    // Attacker should not gain rewards without maintaining deposits
    assert finalAccBalance == 0 => rewardGain == 0,
        "Cannot gain rewards without permanent deposits";
}