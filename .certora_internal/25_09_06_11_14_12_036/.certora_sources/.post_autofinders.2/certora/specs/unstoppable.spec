using Token0 as token0;
using UnstoppableLender as lender;
using ReceiverUnstoppable as receiver; 

methods{
    function _.flashLoan(uint256) external => DISPATCHER(true);
    function _.depositTokens(uint256) external => DISPATCHER(true);
    function _.receiveTokens(address, uint256) external => DISPATCHER(true);
    function _.transfer(address, uint256) external => DISPATCHER(true);
    function _.balanceOf(address) external => DISPATCHER(true);
    
    // Specific method declarations to help with linking
    function lender.poolBalance() external returns (uint256) envfree;
    function lender.damnValuableToken() external returns (address) envfree;
}

// Use the linking information from the config
// ReceiverUnstoppable:pool=UnstoppableLender means receiver.pool == lender
// We need to tell Certora that when receiver calls pool.flashLoan, it's calling lender
definition receiverPoolIsLender() returns bool = true;

// Add an invariant that the receiver's pool storage (slot 0) equals lender
ghost address poolStorage {
    init_state axiom poolStorage == lender;
}

// Hook to ensure that whenever we read slot 0 from receiver, it returns lender
hook Sload address value receiver.(offset 0) {
    require value == lender;
}

// Hook to ensure that receiver's pool can only be set to lender
hook Sstore receiver.(offset 0) address value {
    require value == lender;
}

rule poolBalanceUnchangeAfterFlashLoanExecution(env e) {
    uint256 flashLoanAmount;
    uint256 directTransferAmount;
    address anyUser;
    
    // Ensure linking is correct - the hooks above enforce receiver.pool == lender
    require lender.damnValuableToken() == token0;
    require receiverPoolIsLender();  // Use our definition
    
    // Setup: ensure valid initial state
    require lender != receiver && lender != token0;
    require receiver != token0;
    require anyUser != lender && anyUser != receiver && anyUser != token0;
    require directTransferAmount > 0;
    
    // Assume someone can send tokens directly to the pool
    require token0.balanceOf(e, anyUser) >= directTransferAmount;
    
    // Record balance before any operations
    uint256 poolBalanceBefore = token0.balanceOf(e, lender);
    uint256 internalBalanceBefore = lender.poolBalance();
    require poolBalanceBefore >= flashLoanAmount;
    require poolBalanceBefore == internalBalanceBefore; // Initial invariant should hold
    
    // Step 1: Direct transfer to pool (simulating the attack vector)
    env e2;
    require e2.msg.sender == anyUser;
    token0.transfer(e2, lender, directTransferAmount);
    
    // Step 2: Try to execute a flash loan (this should still work but won't due to the bug)
    env e3;
    require e3.msg.sender != lender && e3.msg.sender != receiver && e3.msg.sender != token0;
    receiver.executeFlashLoan@withrevert(e3, flashLoanAmount);
    
    // The rule expects flash loans to always work (no revert), but this will FAIL
    // when the direct transfer breaks the internal accounting invariant
    assert !lastReverted, "Flash loan should work even after direct transfers";
}