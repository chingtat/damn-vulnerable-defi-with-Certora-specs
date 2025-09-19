using Exchange as exchange;
using TrustfulOracleInitializer as oracleInitializer;
using TrustfulOracle as oracle;

methods {
    // Trustful Oracle envfree methods
    function _.getMedianPrice(string memory symbol) external returns (uint256) envfree;
    function _.postPrice(string memory symbol, uint256 newPrice) external envfree;
    function _.getMedianPrice(string calldata symbol) external returns (uint256) envfree;
    function _.getAllPricesForSymbol(string memory symbol) external returns (uint256[] memory) envfree;
    function _.getPriceBySource(string memory symbol, address source) external returns (uint256) envfree;
    function _.getNumberOfSources() external returns (uint256) envfree;
}

ghost mapping(address => mapping(string => uint256)) ghostPricesBySource {
    init_state axiom forall address source. forall string symbol. ghostPricesBySource[source][symbol] == 0;
}

hook Sload uint256 price oracle.pricesBySource[KEY address source][KEY string symbol] {
    require(ghostPricesBySource[source][symbol] == price);
}

hook Sstore oracle.pricesBySource[KEY address source][KEY string symbol] uint256 price (uint256 oldPrice) {
    ghostPricesBySource[source][symbol] = price;
}

// The pricesBySource should be remaining unchange during buyOne/sellOne
rule pricesBySourceRemainsUnchangedForBuyAction(env e, string symbol, address source) {
    uint256 priceBefore = ghostPricesBySource[source][symbol];
    buyOne();
    uint256 priceAfter = ghostPricesBySource[source][symbol];
    satisfy priceBefore != priceAfter;
}

rule pricesBySourceRemainsUnchangedForSellAction(env e, string symbol, address source) {
    uint256 priceBefore = ghostPricesBySource[source][symbol];
    sellOne();
    uint256 priceAfter = ghostPricesBySource[source][symbol];
    satisfy priceBefore != priceAfter;
}

rule oracleStatesRemainsUnchangedForBuyAction(env e) {
    storage initState = lastStorage;
    buyOne();
    assert lastStorage[oracle] == initState[oracle];
}

rule oracleStatesRemainsUnchangedForSellAction(env e) {
    storage initState = lastStorage;
    sellOne();
    assert lastStorage[oracle] == initState[oracle];
}