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

    function _.approve(address,uint256) external returns (bool) => DISPATCHER(true);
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

    // PRE-CONDITIONS: Set up the stark scenario
    // Legitimate user has permanent deposits (representing normal users)
    uint256 legitimateDepositsBefore = accToken.balanceOf(legitimateUser);
    // Legitimate user has deposits
    require legitimateDepositsBefore > 0;

    // Attacker starts with NO deposits (representing flash loan attacker)
    require accToken.balanceOf(attacker) == 0;

    // Record initial reward balances
    uint256 attackerRewardsBefore = rewardToken.balanceOf(attacker);
    uint256 legitimateRewardsBefore = rewardToken.balanceOf(legitimateUser);

    // System ready for rewards distribution
    require pool.roundNumber() >= 1;
    uint256 lastTimestamp = pool.lastRecordedSnapshotTimestamp();
    require e.block.timestamp >= lastTimestamp + 5 * 24 * 60 * 60;

    // EXECUTE: Any transaction that could trigger the vulnerability
    method f;
    calldataarg args;
    f(e, args);

    // POST-CONDITIONS: Measure the stark exploitation
    uint256 attackerRewardsAfter = rewardToken.balanceOf(attacker);
    uint256 legitimateRewardsAfter = rewardToken.balanceOf(legitimateUser);
    uint256 attackerDepositsAfter = accToken.balanceOf(attacker);

    // Calculate reward gains
    mathint attackerRewardGain = attackerRewardsAfter - attackerRewardsBefore;
    mathint legitimateRewardGain = legitimateRewardsAfter - legitimateRewardsBefore;

    // 1. Attacker gains significant rewards despite having no permanent deposits
    bool attackerGetsRewardsWithoutDeposits = 
    attackerRewardGain > 0 &&              // Attacker got rewards
    attackerDepositsAfter == 0;            // But ends with no deposits (flash loan pattern)

    // 2. Legitimate user with deposits gets ZERO rewards
    bool legitimateUserGetsNothing = 
    legitimateDepositsBefore > 0 &&        // User has deposits
    legitimateRewardGain == 0;             // But gets ZERO rewards

    mathint totalRewardDistributed = attackerRewardGain + legitimateRewardGain;
    bool attackerGetsEverything = 
    totalRewardDistributed > 0 &&          // Some rewards were distributed
    attackerRewardGain == totalRewardDistributed; // Attacker got ALL of them

    // PROVE THE EXPLOITATION EXISTS:
    // This is the clearest possible demonstration of unfairness -
    // User with deposits gets nothing, attacker with no deposits gets everything
    satisfy attackerGetsRewardsWithoutDeposits && 
            legitimateUserGetsNothing && 
            attackerGetsEverything;
}