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

    // Pool functions we want to analyze
    function pool.deposit(uint256) external;
    function pool.withdraw(uint256) external;
    function pool.distributeRewards() external returns (uint256);
}

/**
 * @title Flash Loan Attack Vulnerability Detection
 * @notice This rule proves that the reward distribution can be exploited through flash loans
 * 
 * The vulnerability exists because:
 * 1. Rewards are calculated based on snapshot balances
 * 2. An attacker can deposit right before a new round starts
 * 3. The attacker triggers reward distribution and gets rewards
 * 4. The attacker can then withdraw, completing the flash loan
 */
rule flashLoanRewardExploit(env e) {
    // Setup: Ensure we're in a valid state
    require(e.msg.sender != 0, "Sender must be a valid address");
    
    // Get the current round and timestamp
    uint256 roundBefore = pool.roundNumber();
    uint256 lastSnapshot = pool.lastRecordedSnapshotTimestamp();
    
    // We're interested in the case where a new round can start
    require(e.block.timestamp >= lastSnapshot + 5 * 24 * 60 * 60, 
            "Must be ready for a new reward round");
    
    // Track attacker's initial state
    address attacker = e.msg.sender;
    uint256 attackerAccTokenBefore = accToken.balanceOf(attacker);
    uint256 attackerRewardsBefore = rewardToken.balanceOf(attacker);
    
    // Simulate the attack sequence
    // The attacker performs: deposit -> distributeRewards -> withdraw
    
    // Step 1: Large deposit (simulating flash loan)
    uint256 depositAmount;
    require(depositAmount > 0, "Deposit amount must be positive");
    pool.deposit(e, depositAmount);
    
    // The deposit triggers distributeRewards internally, which creates a new snapshot
    // because we're in a new round (timestamp condition met above)
    
    // Step 2: Withdraw the funds (completing the flash loan)
    pool.withdraw(e, depositAmount);
    
    // Check the exploit result
    uint256 attackerAccTokenAfter = accToken.balanceOf(attacker);
    uint256 attackerRewardsAfter = rewardToken.balanceOf(attacker);
    uint256 roundAfter = pool.roundNumber();
    
    // The vulnerability is proven if:
    // 1. A new round was created (snapshot taken)
    // 2. Attacker got rewards
    // 3. Attacker has no permanent deposits (flash loan pattern)
    
    // Assert the exploit conditions
    assert(
        roundAfter > roundBefore =>  // If a new round started
        (
            attackerRewardsAfter <= attackerRewardsBefore ||  // Either no rewards gained
            attackerAccTokenAfter > 0  // Or attacker must maintain deposits
        ),
        "Flash loan attack vulnerability: Attacker can gain rewards without permanent deposits"
    );
}

/**
 * @title Reward Fairness Invariant
 * @notice Ensures that rewards are proportional to time-weighted deposits
 * 
 * This invariant checks that users cannot gain disproportionate rewards
 * through temporary deposits
 */
invariant rewardFairness(address user)
    // If a user has rewards, they must have maintained deposits
    rewardToken.balanceOf(user) > 0 => accToken.balanceOf(user) > 0
    {
        preserved deposit(uint256 amount) with (env e) {
            require e.msg.sender == user;
            require amount > 0;
        }
        preserved withdraw(uint256 amount) with (env e) {
            require e.msg.sender == user;
        }
        preserved distributeRewards() with (env e) {
            require e.msg.sender == user;
        }
    }