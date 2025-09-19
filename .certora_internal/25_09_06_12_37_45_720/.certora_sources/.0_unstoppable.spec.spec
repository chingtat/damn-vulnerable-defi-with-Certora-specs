using Token0 as token0;
using UnstoppableLender as lender;
using ReceiverUnstoppable as receiver; 

methods{
    // function _.flashLoan(uint256) external => DISPATCHER(true);
    // function _.depositTokens(uint256) external => DISPATCHER(true);
    // function _.receiveTokens(address, uint256) external => DISPATCHER(true);
    // function _.transfer(address, uint256) external => DISPATCHER(true);
    // function _.balanceOf(address) external => DISPATCHER(true);
}

    rule poolBalanceUnchangeAfterFlashLoanExecution(env e) {
        uint256 flashLoanAmount;
        uint256 directTransferAmount;
        address anyUser;
        
        // Setup: ensure valid initial state
        require lender != receiver;
        require anyUser != lender && anyUser != receiver;
        require directTransferAmount > 0;
        
        // Assume someone can send tokens directly to the pool
        require token0.balanceOf(e, anyUser) >= directTransferAmount;
        
        // Record balance before any operations
        uint256 poolBalanceBefore = token0.balanceOf(e, lender);
        require poolBalanceBefore >= flashLoanAmount;
        
        // Step 1: Direct transfer to pool (simulating the attack vector)
        token0.transfer(e, lender, directTransferAmount);
        
        // Step 2: Try to execute a flash loan (this should still work but won't due to the bug)
        receiver.executeFlashLoan@withrevert(e, flashLoanAmount);
        
        // The rule expects flash loans to always work (no revert), but this will FAIL
        // when the direct transfer breaks the internal accounting invariant
        assert !lastReverted, "Flash loan should work even after direct transfers";
    }