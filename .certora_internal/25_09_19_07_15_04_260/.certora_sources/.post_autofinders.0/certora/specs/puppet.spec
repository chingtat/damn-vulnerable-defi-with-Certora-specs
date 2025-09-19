using PuppetPool as pool;
using DamnValuableToken as token;

methods {
    // PuppetPool methods - CVL summary for oracle price simulation
    function pool.computeOraclePrice() external returns (uint256) => computeOraclePriceCVL();

    // Token methods
    function token.balanceOf(address) external returns (uint256) envfree;
}

ghost address ghostOracleAddress;

hook Sload address oracle pool.uniswapOracle {
    require(ghostOracleAddress == oracle);
}

hook Sstore pool.uniswapOracle address oracle {
    ghostOracleAddress = oracle;
}


// Ghost variables for tracking the oracle's balances
ghost mathint ghostOracleETHBalance {
    init_state axiom ghostOracleETHBalance == 10;  // Initial ETH liquidity
}

ghost mathint ghostOracleTokenBalance {
    init_state axiom ghostOracleTokenBalance == 10;  // Initial token liquidity (1:1 ratio)
}

// CVL summary function that computes oracle price from ghost state
function computeOraclePriceCVL() returns uint256 {
    // Range validation to ensure ghost variables are valid uint256 values
    require(ghostOracleETHBalance >= 0 && ghostOracleETHBalance <= max_uint256);
    require(ghostOracleTokenBalance >= 0 && ghostOracleTokenBalance <= max_uint256);

    // Division by zero check (matches SafeMath behavior)
    require(ghostOracleTokenBalance > 0);

    // Perform integer division (same as Solidity's SafeMath.div)
    mathint result = ghostOracleETHBalance / ghostOracleTokenBalance;

    // Result is always <= dividend, so fits in uint256
    return assert_uint256(result);
}

hook Sload uint256 balance token._balances[KEY address account] {
    if (account == ghostOracleAddress) {
        require(ghostOracleTokenBalance == to_mathint(balance));
    }
}

hook Sstore token._balances[KEY address account] uint256 newBalance (uint256 oldBalance) {
    if (account == ghostOracleAddress) {
        ghostOracleTokenBalance = to_mathint(newBalance);
    }
}


// Helper function to simulate Uniswap v1 token-to-ETH swap
// Formula: ethOut = (tokensSold * 997 * ethBalance) / (tokenBalace * 1000 + tokensSold * 997)
function simulateUniswapTokenSwap(env e, uint256 tokensSold) {
    mathint tokensSoldWithFee = tokensSold * 997;
    mathint numerator = tokensSoldWithFee * ghostOracleETHBalance;
    mathint denominator = ghostOracleTokenBalance * 1000 + tokensSoldWithFee;
    mathint ethOut = numerator / denominator;

    // Update ghost state to reflect post-swap balances
    ghostOracleETHBalance = ghostOracleETHBalance - ethOut;
    ghostOracleTokenBalance = ghostOracleTokenBalance + to_mathint(tokensSold);
}


// Rule: Verify that token swap can crash the oracle price
rule ETHCollateralCrashWithSpotPrice(env e, uint256 attackerTokenAmount) {
    // Setup: 1:1 initial ratio
    require(ghostOracleTokenBalance == 10);
    require(ghostOracleETHBalance == 10);
    require(attackerTokenAmount > 0 && attackerTokenAmount <= 100);

    // Verify initial price is 1
    uint256 priceBeforeAttack = computeOraclePrice(e);
    assert priceBeforeAttack == 1;

    // Simulate token swap attack
    simulateUniswapTokenSwap(e, attackerTokenAmount);

    // Verify price can be crashed to 0
    uint256 priceAfterAttack = computeOraclePrice(e);
    satisfy priceAfterAttack == 0;

}
