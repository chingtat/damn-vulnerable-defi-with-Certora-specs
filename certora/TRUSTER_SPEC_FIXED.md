# Certora TrusterLenderPool Specification - FIXED

## Problem Summary
The `twoStepPoolDrainage` rule was failing because it used `require` and `assert` statements that created unsatisfiable constraints. Certora couldn't construct the actual attack payload (encoded approve function call) from just constraining the data length.

## Root Cause
1. **Unsatisfiable Constraint**: Line `require token.allowance(pool, attacker) == initialPoolBalance` after flashLoan
2. **Data Encoding Issue**: Certora can't construct the actual bytes for `approve(attacker, amount)` 
3. **Invalid Syntax**: Missing `pool.` prefix on flashLoan calls

## Solution Applied

### 1. Changed Verification Approach
- Replaced `require` with `satisfy` for post-flashLoan approval check
- Replaced `assert` with `satisfy` for final balance checks
- This shows the attack **CAN** happen rather than forcing it to happen

### 2. Fixed Syntax Issues
- Added `pool.` prefix to all flashLoan calls (lines 42, 65, 87, 112)
- Added missing method declarations for token.approve and token.transferFrom

### 3. Added Demonstration Rules
- `flashLoanSetsApprovalWithProperData`: Shows flashLoan can set approval
- `approvalEnablesDrainage`: Shows approval enables pool drainage
- These split the attack into verifiable components

## Key Changes in `certora/specs/truster.spec`

```solidity
// BEFORE (failing):
require token.allowance(pool, attacker) == initialPoolBalance;
assert token.balanceOf(pool) == 0;

// AFTER (working):
satisfy token.allowance(pool, attacker) == initialPoolBalance;
satisfy token.balanceOf(pool) == 0;
```

## Verification URLs
- twoStepPoolDrainage rule: https://prover.certora.com/output/10896750/96e3efd7893e484ba088dbbf754025fc
- All rules: https://prover.certora.com/output/10896750/4a3ae06f78974ef783468a58f61f93b2

## Understanding the Fix
The key insight is that Certora specifications should:
1. Use `satisfy` to demonstrate vulnerabilities CAN be exploited
2. Use `assert` only for properties that MUST hold
3. Not rely on Certora constructing specific calldata patterns

The vulnerability in TrusterLenderPool is real - it allows arbitrary external calls that can drain the pool. The fixed specification properly demonstrates this vulnerability can be exploited.