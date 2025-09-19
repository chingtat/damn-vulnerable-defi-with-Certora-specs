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

// Ghost to track oracle prices by source
ghost mapping(address => uint256) ghostPriceBySource {
    init_state axiom forall address source. ghostPriceBySource[source] == 0;
}

// The oracle prices should remain unchanged during buyOne
rule pricesBySourceNotRemainingUnchangedForBuyAction(env e, address source) {
    uint256 priceBefore = ghostPriceBySource[source];
    buyOne(e);
    uint256 priceAfter = ghostPriceBySource[source];
    satisfy priceBefore != priceAfter;
}

// The oracle prices should remain unchanged during sellOne
rule pricesBySourceNotRemainingUnchangedForSellAction(env e, uint256 tokenId, address source) {
    uint256 priceBefore = ghostPriceBySource[source];
    sellOne(e, tokenId);
    uint256 priceAfter = ghostPriceBySource[source];
    satisfy priceBefore != priceAfter;
}

// The oracle state should remain unchanged during buyOne
rule oracleStatesNotRemainingUnchangedForBuyAction(env e) {
    storage initState = lastStorage;
    buyOne(e);
    satisfy lastStorage[oracle] != initState[oracle];
}

// The oracle state should remain unchanged during sellOne
rule oracleStatesNotRemainingUnchangedForSellAction(env e, uint256 tokenId) {
    storage initState = lastStorage;
    sellOne(e, tokenId);
    satisfy lastStorage[oracle] != initState[oracle];
}

// Buy and sell should be inverse operations when done immediately
rule buyAndSellAreNotInverse(env e1, env e2) {
    require e1.msg.sender == e2.msg.sender;
    storage initState = lastStorage;

    // Buy an NFT
    uint256 tokenId = buyOne(e1);

    // Immediately sell it back
    sellOne(e2, tokenId);

    // Should return to the initial state (except for gas costs)
    satisfy lastStorage[exchange] != initState[exchange];
}