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
    function token.approve(address, uint256) external returns (bool);
    function token.transferFrom(address, address, uint256) external returns (bool);
    
    // TrusterLenderPool methods
    function pool.flashLoan(uint256, address, address, bytes) external;
    
    // Wildcard summaries for external calls
    function _.approve(address, uint256) external returns (bool) => DISPATCHER(true);
    function _.transferFrom(address, address, uint256) external returns (bool) => DISPATCHER(true);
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