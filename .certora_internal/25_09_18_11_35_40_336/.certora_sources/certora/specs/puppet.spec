using PuppetPool as pool;
using DamnValuableToken as token;

methods {
    // PuppetPool methods
    function pool.computeOraclePrice() external returns (uint256) envfree;

    // Token methods
    function token.balanceOf(address) external returns (uint256) envfree;
}

// Ghost mapping for native ETH balances (simulated, not from storage)
ghost mapping(address => mathint) ghostETHBalances {
    init_state axiom forall address account. ghostETHBalances[account] == 0;
}


ghost mapping(address => mathint) ghostTokenBalances {
    init_state axiom forall address account. ghostTokenBalances[account] == 0;
}

hook Sload uint256 balance token._balances[KEY address account] {
    require(ghostTokenBalances[account] == to_mathint(balance));
}

hook Sstore token._balances[KEY address account] uint256 newBalance (uint256 oldBalance) {
    ghostTokenBalances[account] = to_mathint(newBalance);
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
    mathint numerator = tokensSoldWithFee * ghostETHBalances[pool];
    mathint denominator = ghostTokenBalances[pool] * 1000 + tokensSoldWithFee;
    mathint ethOut = numerator / denominator;

    // Update ghost state to reflect post-swap balances
    ghostETHBalances[pool] = ghostETHBalances[pool] - ethOut;
    ghostTokenBalances[pool] = ghostTokenBalances[pool] + tokensSold;
}


// Rule: Verify that token swap can crash the oracle price
rule ETHCollateralCrashWithSpotPrice(env e, uint256 attackerTokenAmount) {
    // env setup
    address attacker = e.msg.sender;
    require(ghostTokenBalances[pool] > 0);
    require(ghostTokenBalances[pool] == nativeBalances[pool]);
    require(ghostTokenBalances[attacker] < ghostTokenBalances[pool]);
    require(nativeBalances[pool] / ghostTokenBalances[pool] == 1);
    

    // initial state
    uint256 priceBeforeAttack = computeOraclePrice();
    mathint ethToEmptyPoolBefore = ghostTokenBalances[pool] * priceBeforeAttack * 2;


    // Simulate the attack: swap 100 DVT for ETH
    simulateUniswapTokenSwap(e, attackerTokenAmount);

    uint256 priceAfterAttack = computeOraclePrice();
    mathint ethToEmptyPoolAfter = ghostTokenBalances[pool] * priceAfterAttack * 2;

    // After swap: ~0.91 ETH and 110 DVT in pool
    // THE SINGLE ASSERTION: AMM Paradox Check
    assert priceAfterAttack == 0;
    satisfy ethToEmptyPoolBefore > ethToEmptyPoolAfter;
    
}
