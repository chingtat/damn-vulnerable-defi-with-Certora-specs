using PuppetPool as pool;
using DamnValuableToken as token;

methods {
    // PuppetPool methods
    function pool.computeOraclePrice() external returns (uint256) envfree;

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
    // env setup
    address attacker = e.msg.sender;
    require(ghostOracleTokenBalance > 0);
    require(ghostOracleTokenBalance == ghostOracleETHBalance);
    require(attackerTokenAmount < ghostOracleTokenBalance);
    require(ghostOracleETHBalance / ghostOracleTokenBalance == 1);


    // initial state
    uint256 priceBeforeAttack = computeOraclePrice();
    mathint ethToEmptyPoolBefore = ghostOracleTokenBalance * priceBeforeAttack * 2;


    // Simulate the attack: swap tokens for ETH
    simulateUniswapTokenSwap(e, attackerTokenAmount);

    uint256 priceAfterAttack = computeOraclePrice();
    mathint ethToEmptyPoolAfter = ghostOracleTokenBalance * priceAfterAttack * 2;

    // After swap: ETH decreases, tokens increase in pool
    // THE SINGLE ASSERTION: AMM Paradox Check
    satisfy priceAfterAttack == 0;

}
