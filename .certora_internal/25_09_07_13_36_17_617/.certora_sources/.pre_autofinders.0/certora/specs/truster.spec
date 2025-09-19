// The spec of the exploitation
// contracts involved: attcker_address, attacker_contract, pool
// change in tokenAllowance:
// pool: before < after
// change in tokenBalance:
// attacker_address: before = after, attacker_contract: after = before + pool, pool: 0

using Token0 as token;
using TrusterLenderPool as pool;

methods {
    // Explicitly tell Certora these are ERC20 methods
    function token.allowance(address, address) external returns (uint256) envfree;
    function token.balanceOf(address) external returns (uint256) envfree;
    
    // Wildcard summaries for external calls
    function _.approve(address, uint256) external => DISPATCHER(true);
    function _.transferFrom(address, address, uint256) external => DISPATCHER(true);
}

// Ghost variable to track approval changes
ghost mapping(address => mapping(address => uint256)) approvalChanges;

hook Sload uint256 value token._allowances[KEY address owner][KEY address spender] {
    approvalChanges[owner][spender] = value;
}

hook Sstore token._allowances[KEY address owner][KEY address spender] uint256 newValue(uint256 oldValue) {
    approvalChanges[owner][spender] = newValue;
}

// Original rule - will fail, proving vulnerability exists
rule poolAllowancesRemainUnchangedForFlashLoan(env e) {
    address attacker = e.msg.sender;
    uint256 allowanceBefore = token.allowance(pool, attacker);
    
    uint256 borrowAmount;
    address borrower;
    address target;
    bytes data;
    
    pool.flashLoan(e, borrowAmount, borrower, target, data);

    uint256 allowanceAfter = token.allowance(pool, attacker);

    // This assertion FAILS - proving the vulnerability
    assert allowanceBefore == allowanceAfter;
}

// Specific rule demonstrating the approve attack
rule flashLoanCanSetApproval(env e) {
    address attacker = e.msg.sender;
    uint256 poolBalance = token.balanceOf(pool);

    // Initital state: no approval
    require token.allowance(pool, attacker) == 0;
    require poolBalance > 0;

    // Attack: flashLoan with arbitrary data that could be approve call
    uint256 borrowAmount = 0;
    address borrower = attacker;
    address target = token;
    bytes data;

    pool.flashLoan(e, borrowAmount, borrower, target, data);
    
    // This can be satisfied - showing the attack is possible
    satisfy token.allowance(pool, attacker) == poolBalance;
}

// Rule showing the complete two-step attack - using satisfy to show it CAN happen
rule twoStepPoolDrainage(env e1, env e2) {
    address attacker = e1.msg.sender;
    require e2.msg.sender == attacker;

    uint256 initialPoolBalance = token.balanceOf(pool);
    uint256 initialAttackerBalance = token.balanceOf(attacker);

    require initialPoolBalance > 0;
    require token.allowance(pool, attacker) == 0;

    // Step 1: Get approval via flashLoan with properly constrained data
    bytes data;
    // Constrain data to be a valid approve(address,uint256) encoding
    // 4 bytes selector + 32 bytes address + 32 bytes uint256 = 68 bytes
    require data.length == 68;
    pool.flashLoan(e1, 0, attacker, token, data);

    // Model the expected effect of the approve call
    // After flashLoan with proper data, pool CAN approve attacker
    satisfy token.allowance(pool, attacker) == initialPoolBalance;

    // Step 2: Drain pool using approval
    token.transferFrom(e2, pool, attacker, initialPoolBalance);

    // Show that the attack CAN succeed
    satisfy token.balanceOf(pool) == 0;
    satisfy token.balanceOf(attacker) == initialAttackerBalance + initialPoolBalance;
}

// Split demonstration - Part 1: flashLoan can set approval
rule flashLoanSetsApprovalWithProperData(env e) {
    address attacker = e.msg.sender;
    uint256 poolBalance = token.balanceOf(pool);
    
    require token.allowance(pool, attacker) == 0;
    require poolBalance > 0;
    
    bytes data;
    require data.length == 68; // Proper size for approve call
    
    pool.flashLoan(e, 0, attacker, token, data);
    
    // Show that approval CAN be set to pool balance
    satisfy token.allowance(pool, attacker) == poolBalance;
}

// Split demonstration - Part 2: with approval, pool can be drained
rule approvalEnablesDrainage(env e) {
    address attacker = e.msg.sender;
    uint256 poolBalance = token.balanceOf(pool);
    uint256 attackerBalanceBefore = token.balanceOf(attacker);
    
    // Assume approval exists (from Part 1)
    require token.allowance(pool, attacker) == poolBalance;
    require poolBalance > 0;
    
    token.transferFrom(e, pool, attacker, poolBalance);
    
    // These WILL hold if approval exists
    assert token.balanceOf(pool) == 0;
    assert token.balanceOf(attacker) == attackerBalanceBefore + poolBalance;
}