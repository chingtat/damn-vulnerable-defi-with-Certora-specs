# Deep Technical Analysis: Why You Cannot Make AMM Oracle Price = 0

## The Critical Misconception

**INCORRECT USER UNDERSTANDING**: "Trading a tiny amount of DVT for ETH will make computeOraclePrice() return 0"

**MATHEMATICAL REALITY**: This is impossible due to the fundamental mathematics of Automated Market Makers (AMMs)

## 1. Understanding the Oracle Formula

The PuppetPool oracle uses this simple formula:
```solidity
function computeOraclePrice() public view returns (uint256) {
    return uniswapOracle.balance.div(token.balanceOf(uniswapOracle));
}
```

This gives us: **Price = ETH_balance / DVT_balance**

For the price to be 0, we would need: ETH_balance = 0 OR DVT_balance = ∞

## 2. Uniswap V1 AMM Mathematics: The Constant Product Formula

Uniswap V1 uses the constant product formula: **x × y = k**

Where:
- x = ETH reserve
- y = DVT reserve
- k = constant (invariant)

### Initial State
```
ETH_reserve = 10 ETH
DVT_reserve = 10 DVT
k = 10 × 10 = 100
Price = 10 ETH / 10 DVT = 1 ETH per DVT
```

## 3. ASCII Art: What Actually Happens When Trading DVT → ETH

### Scenario A: Trading 1 DVT for ETH (Small Amount)

```
BEFORE TRADE:
┌─────────────────────────────────────┐
│     Uniswap Pool State              │
│  ┌─────────────┬─────────────────┐  │
│  │ ETH: 10     │ DVT: 10         │  │
│  │             │                 │  │
│  └─────────────┴─────────────────┘  │
│  k = 10 × 10 = 100                  │
│  Price = 10/10 = 1.0                │
└─────────────────────────────────────┘

TRADE: 1 DVT → ? ETH
┌─────────────────────────────────────┐
│ Using formula: Δy = x×Δx/(y+Δx)     │
│ ETH_out = 10×1/(10+1) = 10/11       │
│ ETH_out ≈ 0.909 ETH                 │
└─────────────────────────────────────┘

AFTER TRADE:
┌─────────────────────────────────────┐
│     New Pool State                  │
│  ┌─────────────┬─────────────────┐  │
│  │ ETH: 9.091  │ DVT: 11         │  │
│  │             │                 │  │
│  └─────────────┴─────────────────┘  │
│  k = 9.091 × 11 ≈ 100              │
│  Price = 9.091/11 ≈ 0.826          │
└─────────────────────────────────────┘
```

**Result**: Price dropped from 1.0 to 0.826, NOT to 0!

### Scenario B: Trading 100 DVT for ETH (Large Amount)

```
BEFORE TRADE:
┌─────────────────────────────────────┐
│     Uniswap Pool State              │
│  ┌─────────────┬─────────────────┐  │
│  │ ETH: 10     │ DVT: 10         │  │
│  │             │                 │  │
│  └─────────────┴─────────────────┘  │
│  k = 10 × 10 = 100                  │
│  Price = 10/10 = 1.0                │
└─────────────────────────────────────┘

TRADE: 100 DVT → ? ETH
┌─────────────────────────────────────┐
│ Using formula: Δy = x×Δx/(y+Δx)     │
│ ETH_out = 10×100/(10+100)           │
│ ETH_out = 1000/110 ≈ 9.09 ETH       │
└─────────────────────────────────────┘

AFTER TRADE:
┌─────────────────────────────────────┐
│     New Pool State                  │
│  ┌─────────────┬─────────────────┐  │
│  │ ETH: 0.91   │ DVT: 110        │  │
│  │             │                 │  │
│  └─────────────┴─────────────────┘  │
│  k = 0.91 × 110 ≈ 100              │
│  Price = 0.91/110 ≈ 0.0083         │
└─────────────────────────────────────┘
```

**Result**: Price drops dramatically to ~0.008, but still NOT 0!

## 4. Mathematical Proof: Why Price Can Never Be 0

### The Limit Analysis

As we trade more and more DVT for ETH:

```
Price = ETH_remaining / DVT_total

For any trade amount T:
ETH_remaining = k / (DVT_initial + T)
DVT_total = DVT_initial + T

Price = (k/(DVT_initial + T)) / (DVT_initial + T)
Price = k / (DVT_initial + T)²

As T → ∞: Price → 0, but never equals 0
```

### Visual Representation of Price Decay

```
Price vs DVT Traded:

1.0 ┤
    │ ╲
0.8 ┤  ╲
    │   ╲
0.6 ┤    ╲
    │     ╲
0.4 ┤      ╲
    │       ╲╲
0.2 ┤         ╲╲
    │           ╲╲___
0.0 ┤             ╲╲╲╲____________
    └─────┬─────┬─────┬─────┬─────
          10    50    100   500   DVT Traded

The curve approaches 0 but never reaches it!
```

## 5. The Actual Exploit Strategy

### Step-by-Step Correct Approach

```
STEP 1: Initial State Analysis
┌─────────────────────────────────────┐
│ Attacker: 100 DVT                   │
│ Uniswap:  10 ETH, 10 DVT           │
│ Price:    1.0 ETH/DVT               │
│ Borrow Cost: 2 × 100 × 1.0 = 200 ETH│
└─────────────────────────────────────┘

STEP 2: Massive DVT Dump
┌─────────────────────────────────────┐
│ Trade 100 DVT → ~9.09 ETH           │
│ New Uniswap: 0.91 ETH, 110 DVT     │
│ New Price: 0.91/110 ≈ 0.008 ETH/DVT │
│ New Borrow Cost: 2×100×0.008 = 1.6 ETH│
└─────────────────────────────────────┘

STEP 3: Borrow at Crashed Price
┌─────────────────────────────────────┐
│ Send 1.6 ETH to borrow 100 DVT      │
│ Actually borrow 10,000 DVT (all!)   │
│ Cost: 2×10,000×0.008 = 160 ETH      │
│ (But we have 9.09 ETH from trade)   │
└─────────────────────────────────────┘
```

## 6. Key Mathematical Insights

### Why Large Amounts Matter

The AMM formula for output is:
```
ETH_out = (ETH_reserve × DVT_in) / (DVT_reserve + DVT_in)
```

With larger DVT_in:
- Denominator grows slower than numerator initially
- More ETH extracted per unit DVT
- Price impact becomes exponential, not linear

### The 0.997 Fee Factor

Uniswap V1 includes a 0.3% fee:
```solidity
function calculateTokenToEthInputPrice(tokensSold, tokensInReserve, etherInReserve) {
    return tokensSold.mul(new BN('997')).mul(etherInReserve).div(
        (tokensInReserve.mul(new BN('1000')).add(tokensSold.mul(new BN('997'))))
    )
}
```

This means you get 99.7% of the theoretical output, but the price calculation ignores fees.

## 7. Why Your Understanding Was Wrong

### Common Misconceptions

1. **"Tiny trades have big impact"** → FALSE
   - AMM impact is proportional to trade size relative to liquidity
   - Small trades have minimal price impact

2. **"Price can reach exactly 0"** → MATHEMATICALLY IMPOSSIBLE
   - Asymptotic approach to 0, never reaching it
   - Would require infinite tokens or zero ETH

3. **"Any trade direction works"** → FALSE
   - Must trade DVT → ETH to reduce DVT price
   - Trading ETH → DVT would increase DVT price

### The Correct Insight

The exploit works because:
1. **Large relative trade size** (100 DVT vs 10 DVT reserve = 10x multiplier)
2. **Massive price impact** due to constant product formula
3. **Oracle manipulation** through legitimate market mechanics
4. **Economic arbitrage** between manipulated price and real value

## 8. Conclusion

The Puppet challenge demonstrates:
- AMM price manipulation through large trades
- Oracle dependency vulnerabilities
- Economic attack vectors in DeFi

**Key Takeaway**: Understanding the mathematical foundations of AMMs is crucial for both exploit development and security analysis. The attack relies on economic principles, not edge cases or bugs.

The price CANNOT be 0, but it CAN be made very small (0.008) through legitimate large trades, which is sufficient for the exploit.