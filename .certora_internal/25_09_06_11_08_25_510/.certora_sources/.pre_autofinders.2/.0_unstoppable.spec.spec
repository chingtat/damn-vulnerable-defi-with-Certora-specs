using Token0 as token0;
using UnstoppableLender as lender;
using ReceiverUnstoppable as receiver; 

methods{
    // Use NONDET for cross-contract calls to ensure proper linking
    function _.flashLoan(uint256) external => NONDET;
    function _.depositTokens(uint256) external => NONDET;
    function _.receiveTokens(address, uint256) external => NONDET;
    function _.transfer(address, uint256) external => DISPATCHER(true);
    function _.balanceOf(address) external => DISPATCHER(true);
    
    // Specific method declarations
    function lender.poolBalance() external returns (uint256) envfree;
    function lender.damnValuableToken() external returns (address) envfree;
    function lender.flashLoan(uint256) external;
    function receiver.executeFlashLoan(uint256) external;
}

rule poolBalanceUnchangeAfterFlashLoanExecution(env e) {
    uint256 flashLoanAmount;
    uint256 directTransferAmount;
    address anyUser;
    
    // The linking from the config ensures these relationships
    require lender.damnValuableToken() == token0;
    
    // Ensure the pool linking remains consistent
    // The ghost variable tracks that receiver's pool points to lender
    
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