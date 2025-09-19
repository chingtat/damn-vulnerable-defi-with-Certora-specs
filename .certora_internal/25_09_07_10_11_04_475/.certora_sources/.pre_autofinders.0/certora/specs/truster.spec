// The spec of the exploitation
// contracts involved: attcker_address, attacker_contract, pool
// change in tokenAllowance:
// pool: before < after
// change in tokenBalance:
// attacker_address: before = after, attacker_contract: after = before + pool, pool: 0

using Token0 as token;
using TrusterLenderPool as pool;

methods{
    function _.allowance(address, address) external => DISPATCHER(true);
}

rule poolAllowancesRemainUnchangedForFlashLoan(env e) {
    address anyAddress;
    uint256 allowanceBefore = token.allowance(e, pool, anyAddress);
    
    uint256 borrowAmount;
    address borrower;
    address target;
    bytes data;
    
    pool.flashLoan(e, borrowAmount, borrower, target, data);

    uint256 allowanceAfter = token.allowance(e, pool, anyAddress);

    assert allowanceBefore == allowanceAfter;
}