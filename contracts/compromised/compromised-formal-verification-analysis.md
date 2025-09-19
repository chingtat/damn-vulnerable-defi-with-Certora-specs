# Formal Verification Analysis: Compromised Challenge

## Executive Summary

The Compromised challenge demonstrates a critical limitation of formal verification: **off-chain vulnerabilities cannot be detected by on-chain formal verification tools**. The root vulnerability (private key leakage) occurs entirely outside the blockchain, yet its economic consequences can be specified and detected through invariants.

## Vulnerability Analysis

### Attack Vector Breakdown

1. **Off-Chain Component (UNDETECTABLE)**: Private keys of two oracle sources leak via hex-encoded data in HTTP responses
2. **On-Chain Component (DETECTABLE)**: Compromised oracles manipulate prices to drain the exchange

### What Certora CAN Detect

#### 1. Economic Invariants Violations
- Exchange balance should not decrease dramatically without legitimate NFT sales
- Oracle price changes should have reasonable bounds
- Price manipulation patterns that enable arbitrage attacks

#### 2. Trust Model Violations
- Centralized control by small oracle subset
- Lack of price change rate limiting
- Missing sanity checks on price updates

#### 3. System State Inconsistencies
- NFT prices that exceed exchange balance
- Atomic buy-low/sell-high patterns
- Exchange fund drainage scenarios

### What Certora CANNOT Detect

#### 1. Off-Chain Security Issues
- Private key management
- Key leakage via HTTP responses
- Compromised infrastructure
- Social engineering attacks

#### 2. External Dependencies
- Quality of oracle data sources
- Network-level attacks
- Side-channel attacks on key material

## Certora Specification Examples

### Rule 1: Exchange Balance Protection

```solidity
// Rule: Exchange balance should not decrease by more than legitimate NFT value
rule exchangeBalanceProtection {
    env e;
    uint256 balanceBefore = nativeBalances[exchange];
    uint256 tokenId;

    sellOne(e, tokenId);

    uint256 balanceAfter = nativeBalances[exchange];
    uint256 pricePaid = balanceBefore - balanceAfter;

    // Price paid should not exceed reasonable bounds
    assert pricePaid <= MAX_REASONABLE_NFT_PRICE;

    // Should not drain more than X% of exchange in single transaction
    assert pricePaid <= balanceBefore / 10; // Max 10% drain per tx
}
```

### Rule 2: Oracle Price Manipulation Detection

```solidity
// Rule: Detect suspicious price changes that enable arbitrage
rule detectPriceManipulation {
    env e1; env e2; env e3;

    uint256 initialPrice = oracle.getMedianPrice(e1, "DVNFT");

    // Simulate oracle price updates
    oracle.postPrice(e2, "DVNFT", lowPrice);
    uint256 manipulatedPrice = oracle.getMedianPrice(e2, "DVNFT");

    // Buy at low price
    uint256 tokenId = exchange.buyOne(e2);

    // Price increases dramatically
    oracle.postPrice(e3, "DVNFT", highPrice);
    uint256 inflatedPrice = oracle.getMedianPrice(e3, "DVNFT");

    // This pattern should be flagged
    assert !(manipulatedPrice < initialPrice / 100 &&
             inflatedPrice > initialPrice * 10);
}
```

### Rule 3: Oracle Centralization Risk

```solidity
// Rule: System should not be controllable by minority of oracles
rule oracleCentralizationRisk {
    env e;
    uint256 totalSources = oracle.getNumberOfSources(e);

    // For 3 oracles, 2 should not be able to fully control median
    require totalSources == 3;

    uint256 price1 = 1 ether;
    uint256 price2 = 1 ether;
    uint256 price3 = 1000 ether; // One honest oracle

    // Two malicious oracles set same price
    oracle.postPrice(e, "DVNFT", price1); // Source 0
    oracle.postPrice(e, "DVNFT", price2); // Source 1
    oracle.postPrice(e, "DVNFT", price3); // Source 2 (honest)

    uint256 medianPrice = oracle.getMedianPrice(e, "DVNFT");

    // Median should not be fully controlled by 2/3 oracles
    // This rule would fail, exposing the centralization risk
    assert medianPrice == price3; // This fails - median is price1
}
```

### Rule 4: Economic Consistency

```solidity
// Rule: NFT buy/sell operations should maintain economic consistency
rule economicConsistency {
    env eBuy; env eSell;

    uint256 exchangeBalanceBefore = nativeBalances[exchange];
    uint256 attackerBalanceBefore = nativeBalances[eBuy.msg.sender];

    // Buy NFT
    uint256 tokenId = exchange.buyOne(eBuy);

    uint256 exchangeBalanceAfterBuy = nativeBalances[exchange];
    uint256 attackerBalanceAfterBuy = nativeBalances[eBuy.msg.sender];

    // Calculate buy price
    uint256 buyPrice = attackerBalanceBefore - attackerBalanceAfterBuy;

    // Approve and sell NFT
    token.approve(eSell, exchange, tokenId);
    exchange.sellOne(eSell, tokenId);

    uint256 exchangeBalanceAfterSell = nativeBalances[exchange];
    uint256 attackerBalanceAfterSell = nativeBalances[eBuy.msg.sender];

    // Calculate sell price
    uint256 sellPrice = attackerBalanceAfterSell - attackerBalanceAfterBuy;

    // Profit should not exceed unreasonable bounds
    uint256 profit = sellPrice > buyPrice ? sellPrice - buyPrice : 0;
    assert profit <= MAX_REASONABLE_PROFIT_PER_NFT;

    // Exchange should not lose more than reasonable amount
    uint256 exchangeLoss = exchangeBalanceBefore - exchangeBalanceAfterSell;
    assert exchangeLoss <= MAX_REASONABLE_EXCHANGE_LOSS;
}
```

### Rule 5: Atomic Arbitrage Detection

```solidity
// Rule: Detect atomic arbitrage patterns within single block
rule atomicArbitrageDetection {
    env e;

    uint256 initialExchangeBalance = nativeBalances[exchange];
    uint256 initialAttackerBalance = nativeBalances[e.msg.sender];

    // Attacker's net position change
    uint256 finalExchangeBalance = nativeBalances[exchange];
    uint256 finalAttackerBalance = nativeBalances[e.msg.sender];

    uint256 exchangeLoss = initialExchangeBalance - finalExchangeBalance;
    uint256 attackerGain = finalAttackerBalance - initialAttackerBalance;

    // Flag if attacker gains significant portion of exchange balance in one tx
    assert !(attackerGain > initialExchangeBalance / 2);

    // Flag if exchange loses majority of funds in single tx
    assert !(exchangeLoss > initialExchangeBalance / 2);
}
```

## Invariants That Would Expose the Vulnerability

### System-Level Invariants

```solidity
invariant exchangeSolvency()
    nativeBalances[exchange] >= MIN_EXCHANGE_RESERVE

invariant priceStability()
    oracle.getMedianPrice("DVNFT") <= MAX_REASONABLE_PRICE &&
    oracle.getMedianPrice("DVNFT") >= MIN_REASONABLE_PRICE

invariant noSingleTxDrainage()
    forall address user.
    (nativeBalances[user] - old(nativeBalances[user])) <=
    old(nativeBalances[exchange]) / MAX_SINGLE_TX_DRAIN_RATIO
```

## Formal Verification Limitations

### Fundamental Constraints

1. **Trust Boundary**: Cannot verify off-chain components
2. **Cryptographic Assumptions**: Cannot detect key compromise
3. **External Dependencies**: Cannot verify oracle data integrity
4. **Social Factors**: Cannot model human behavior/social engineering

### Detection Lag

Even with perfect invariants, formal verification can only detect:
- **Post-exploit**: After malicious transactions execute
- **Pattern-based**: Requires recognizable on-chain patterns
- **State-dependent**: Only when contract state becomes invalid

### Recommended Mitigations

1. **Rate Limiting**: Implement price change velocity limits
2. **Circuit Breakers**: Automatic pause on extreme price movements
3. **Multi-Oracle Diversity**: Require larger oracle sets (5+ sources)
4. **Delay Mechanisms**: Time delays between price updates and usage
5. **Monitoring**: Off-chain monitoring for suspicious patterns

## Conclusion

The Compromised challenge perfectly illustrates formal verification's scope:

**Strengths:**
- Can detect economic exploitation patterns
- Exposes trust model assumptions
- Validates system-level invariants
- Provides mathematical proof of properties

**Limitations:**
- Cannot prevent private key compromise
- No visibility into off-chain infrastructure
- Reactive rather than proactive security
- Cannot model human/social factors

**Key Insight**: The most sophisticated on-chain formal verification cannot protect against off-chain security failures. Defense-in-depth requires both mathematical proofs AND operational security practices.

The challenge demonstrates that while formal verification is powerful for detecting on-chain economic attacks, it must be complemented by robust off-chain security practices, monitoring systems, and careful trust model design.