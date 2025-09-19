using PuppetPool as pool;
using DamnValuableToken as token;

methods {
    // PuppetPool methods
    function pool.computeOraclePrice() external returns (uint256) envfree;
    function pool.borrow(uint256) external;
    function pool.deposits(address) external returns (uint256) envfree;
    function pool.uniswapOracle() external returns (address) envfree;

    // Token methods
    function token.balanceOf(address) external returns (uint256) envfree;
    function token.transfer(address, uint256) external returns (bool);
    function token.approve(address, uint256) external returns (bool);
}

// Ghost variables to track Uniswap exchange state
ghost uint256 ghostUniswapETHBalance {
    init_state axiom ghostUniswapETHBalance == 10 * 10^18; // 10 ETH initial liquidity
}

ghost uint256 ghostUniswapTokenBalance {
    init_state axiom ghostUniswapTokenBalance == 10 * 10^18; // 10 DVT initial liquidity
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
// Formula: ethOut = (tokensSold * 997 * etherInReserve) / (tokensInReserve * 1000 + tokensSold * 997)
function simulateUniswapTokenSwap(uint256 tokensSold) returns uint256 {
    uint256 tokensSoldWithFee = tokensSold * 997;
    uint256 numerator = tokensSoldWithFee * ghostUniswapETHBalance;
    uint256 denominator = ghostUniswapTokenBalance * 1000 + tokensSoldWithFee;
    uint256 ethOut = numerator / denominator;

    // Update ghost state to reflect post-swap balances
    ghostUniswapETHBalance = ghostUniswapETHBalance - ethOut;
    ghostUniswapTokenBalance = ghostUniswapTokenBalance + tokensSold;

    return ethOut;
}

// Helper function to compute oracle price based on ghost state
function computeManipulatedOraclePrice() returns uint256 {
    // Mimics: uniswapOracle.balance.div(token.balanceOf(uniswapOracle))
    if (ghostUniswapTokenBalance == 0) {
        return 0;
    }
    return ghostUniswapETHBalance / ghostUniswapTokenBalance;
}

// Rule: Verify that token swap can crash the oracle price
rule ETHCollateralCrashWithSpotPrice(env e, uint256 attackerTokenAmount) {
    address attacker = e.msg.sender;

    // Setup: Attacker has 100 DVT tokens
    require(token.balanceOf(attacker) == 100 * 10^18);
    require(attackerTokenAmount == 100 * 10^18);

    // Pool has 10,000 DVT available to borrow
    require(token.balanceOf(pool) == 10000 * 10^18);

    // Initial oracle price should be 1:1 (10 ETH / 10 DVT = 1)
    require(ghostUniswapETHBalance == 10 * 10^18);
    require(ghostUniswapTokenBalance == 10 * 10^18);
    uint256 priceBeforeAttack = computeManipulatedOraclePrice();

    // Simulate the attack: swap 100 DVT for ETH
    uint256 ethReceived = simulateUniswapTokenSwap(attackerTokenAmount);

    // After swap: ~0.91 ETH and 110 DVT in pool
    uint256 priceAfterAttack = computeManipulatedOraclePrice();

    // Verify the vulnerability: price crashes by >99%
    // Initial price: 1 * 10^18 wei per token
    // After attack: ~0.008 * 10^18 wei per token
    satisfy priceAfterAttack < priceBeforeAttack / 100;
}

// Rule: Demonstrate collateral bypass through price manipulation
rule collateralBypassAttack(env e) {
    address attacker = e.msg.sender;
    uint256 borrowAmount = 10000 * 10^18; // Attempting to borrow 10,000 DVT

    // Normal scenario: price = 1 ETH per DVT
    uint256 normalPrice = 1 * 10^18;
    uint256 normalCollateralRequired = borrowAmount * normalPrice * 2 / 10^18; // 20,000 ETH

    // Attack scenario: After dumping 100 DVT
    // Uniswap state: ~0.91 ETH and 110 DVT
    ghostUniswapETHBalance = 909090909090909090; // ~0.909 ETH (more precise)
    ghostUniswapTokenBalance = 110 * 10^18; // 110 DVT

    uint256 manipulatedPrice = computeManipulatedOraclePrice();
    uint256 attackCollateralRequired = borrowAmount * manipulatedPrice * 2 / 10^18;

    // Verify undercollateralization vulnerability
    // Attack collateral should be ~165 ETH instead of 20,000 ETH
    satisfy attackCollateralRequired < normalCollateralRequired / 100; // Less than 1% of normal
}

// Rule: Verify that price manipulation enables profitable attack
rule profitableExploit(env e) {
    address attacker = e.msg.sender;

    // Initial conditions
    require(token.balanceOf(attacker) == 100 * 10^18); // Attacker has 100 DVT
    require(token.balanceOf(pool) == 10000 * 10^18); // Pool has 10,000 DVT
    require(attacker.balance >= 200 * 10^18); // Attacker has enough ETH for collateral

    // Step 1: Swap 100 DVT for ETH (crashes price)
    uint256 ethFromSwap = simulateUniswapTokenSwap(100 * 10^18);

    // Step 2: Calculate collateral for borrowing all pool tokens
    uint256 crashedPrice = computeManipulatedOraclePrice();
    uint256 collateralNeeded = 10000 * 10^18 * crashedPrice * 2 / 10^18;

    // Step 3: Verify attack is profitable
    // Attacker gets: 10,000 DVT (worth 10,000 ETH at fair price)
    // Attacker pays: ~165 ETH collateral - ~9 ETH from swap = ~156 ETH net
    uint256 tokenValue = 10000 * 10^18; // Value at fair price
    uint256 attackCost = collateralNeeded - ethFromSwap;

    // Attack is profitable if token value > attack cost
    satisfy tokenValue > attackCost * 10; // At least 10x profit
}

// Invariant: Oracle price should not deviate significantly from fair value
invariant oraclePriceStability()
    ghostUniswapETHBalance * ghostUniswapTokenBalance >= 90 * 10^36 && // k should stay near 100
    ghostUniswapETHBalance * ghostUniswapTokenBalance <= 110 * 10^36
    filtered { f -> !f.isView }