using Token0 as token0;
using UnstoppableLender as lender;
using ReceiverUnstoppable as receiver; 

methods{
    function _.flashLoan(uint256) external => DISPATCHER(true);
    function _.depositTokens(uint256) external => DISPATCHER(true);
    function _.receiveTokens(address, uint256) external => DISPATCHER(true);
}

    rule poolBalanceUnchangeAfterFlashLoanExecution(env e) {
        uint256 amount;
        require lender != receiver;
        uint256 poolBalanceBefore = token0.balanceOf(e, lender);
        receiver.executeFlashLoan(e, amount);
        uint256 poolBalanceAfter = token0.balanceOf(e, lender);
        assert poolBalanceBefore == poolBalanceAfter;
    }