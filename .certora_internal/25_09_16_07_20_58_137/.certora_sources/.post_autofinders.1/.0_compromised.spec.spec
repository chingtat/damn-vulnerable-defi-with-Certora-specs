using Exchange as exchange;
using TrustfulOracleInitializer as oracleInitializer;
using TrustfulOracle as oracle;

methods {
    // Trustful Oracle methods
    function _.getMedianPrice(string) external envfree;
    function _.postPrice(string, uint256) external envfree;
    function _.getAllPricesForSymbol(string) external envfree;
    function _.getPriceBySource(string, address) external envfree;
    function _.getNumberOfSources() external envfree;

    // Exchange methods
    function exchange.buyOne() external returns (uint256);
    function exchange.sellOne(uint256) external;
}

// The oracle state should remain unchanged during buyOne
rule oracleStatesRemainsUnchangedForBuyAction(env e) {
    storage initState = lastStorage;
    exchange.buyOne(e);
    assert lastStorage[oracle] == initState[oracle];
}

// The oracle state should remain unchanged during sellOne
rule oracleStatesRemainsUnchangedForSellAction(env e, uint256 tokenId) {
    storage initState = lastStorage;
    exchange.sellOne(e, tokenId);
    assert lastStorage[oracle] == initState[oracle];
}

// Buy and sell should be inverse operations when done immediately
rule buyAndSellAreInverse(env e1, env e2) {
    require e1.msg.sender == e2.msg.sender;
    storage initState = lastStorage;

    // Buy an NFT
    uint256 tokenId = exchange.buyOne(e1);

    // Immediately sell it back
    exchange.sellOne(e2, tokenId);

    // Should return to the initial state (except for gas costs)
    assert lastStorage[exchange] == initState[exchange];
}