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

// Ghost to track oracle prices
ghost mapping(address => uint256) ghostETHPriceBySource {
    init_state axiom forall address source. ghostETHPriceBySource[source] == 0;
}

// Hook for tracking oracle price changes for DVNFT symbol
hook Sload uint256 price oracle.pricesBySource[KEY address source]["DVNFT"] {
    require(ghostETHPriceBySource[source] == price);
}

hook Sstore oracle.pricesBySource[KEY address source]["DVNFT"] uint256 price (uint256 oldPrice) {
    ghostETHPriceBySource[source] = price;
}

// The oracle prices should remain unchanged during buyOne
rule pricesBySourceRemainsUnchangedForBuyAction(env e, address source) {
    uint256 priceBefore = ghostETHPriceBySource[source];
    exchange.buyOne(e);
    uint256 priceAfter = ghostETHPriceBySource[source];
    satisfy priceBefore != priceAfter;
}

// The oracle prices should remain unchanged during sellOne
rule pricesBySourceRemainsUnchangedForSellAction(env e, uint256 tokenId, address source) {
    uint256 priceBefore = ghostETHPriceBySource[source];
    exchange.sellOne(e, tokenId);
    uint256 priceAfter = ghostETHPriceBySource[source];
    satisfy priceBefore != priceAfter;
}

// Oracle state should remain unchanged during buy
rule oracleStatesRemainsUnchangedForBuyAction(env e) {
    storage initState = lastStorage;
    exchange.buyOne(e);
    assert lastStorage[oracle] == initState[oracle];
}

// Oracle state should remain unchanged during sell
rule oracleStatesRemainsUnchangedForSellAction(env e, uint256 tokenId) {
    storage initState = lastStorage;
    exchange.sellOne(e, tokenId);
    assert lastStorage[oracle] == initState[oracle];
}