using PuppetPool as pool;
using DamnValuableToken as token;

methods {
    // PuppetPool methods
    function pool.computeOraclePrice() external returns (uint256) envfree;

    // Token methods
    function token.balanceOf(address) external returns (uint256) envfree;
}


// Ghost mapping for deposits tracking
ghost mapping(address => uint256) ghostDeposits {
    init_state axiom forall address user. ghostDeposits[user] == 0;
}

// Hook for tracking deposits storage
hook Sload uint256 value pool.deposits[KEY address user] {
    require(ghostDeposits[user] == value);
}

hook Sstore pool.deposits[KEY address user] uint256 newValue (uint256 oldValue) {
    ghostDeposits[user] = newValue;
}

// Helper function to simulate Uniswap v1 token-to-ETH swap
// Formula: ethOut = (tokensSold * 997 * ethBalance) / (tokenBalace * 1000 + tokensSold * 997)
function simulateUniswapTokenSwap(uint256 tokensSold) {
    uint256 tokensSoldWithFee = to_uint256(tokensSold) * 997;
    uint256 numerator = tokensSoldWithFee * ethBalance;
    uint256 denominator = tokenBalace * 1000 + tokensSoldWithFee;
    uint256 ethOut = numerator / denominator;

    // Update ghost state to reflect post-swap balances
    nativeBalances[pool] = nativeBalances[pool] - ethOut;
    token.balanceOf(pool) = token.balanceOf(pool) + to_mathint(tokensSold);
}


// Rule: Verify that token swap can crash the oracle price
rule ETHCollateralCrashWithSpotPrice(env e, uint256 attackerTokenAmount) {
    // env setup
    address attacker = e.msg.sender;
    require(token.balanceOf(pool) > 0);
    require(token.balanceOf(pool) == nativeBalances[pool]);
    require(token.balanceOf(attacker) < token.balanceOf(pool));
    require(nativeBalances[pool] / token.balanceOf(pool) == 1);
    

    // initial state
    uint256 priceBeforeAttack = computeOraclePrice();
    mathint ethToEmptyPoolBefore = totalPoolTokens * priceBeforeAttack * 2;


    // Simulate the attack: swap 100 DVT for ETH
    simulateUniswapTokenSwap(attackerTokenAmount);

    uint256 priceAfterAttack = computeOraclePrice();
    mathint ethToEmptyPoolAfter = token.balanceOf(pool) * priceAfterAttack * 2;

    // After swap: ~0.91 ETH and 110 DVT in pool
    // THE SINGLE ASSERTION: AMM Paradox Check
    satisfy ethToEmptyPoolBefore > ethToEmptyPoolAfter;
}
