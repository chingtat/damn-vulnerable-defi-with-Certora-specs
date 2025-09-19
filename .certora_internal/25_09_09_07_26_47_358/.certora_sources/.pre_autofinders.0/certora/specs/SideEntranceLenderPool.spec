using SideEntranceLenderPool as pool;

ghost mapping(address => uint256) ghostBalances;

hook Sload uint256 value pool.balances[KEY address owner] {
    require(ghostBalances[owner] == value);
}

hook Sstore pool.balances[KEY address owner] uint256 newValue(uint256 oldValue){
    ghostBalances[owner] = newValue;
}

// check the internal balance of Attcker increased after calling flashloan
rule balancesOfAttackerIncreasesAfterFlashLoan(env e) {
    address attacker = e.msg.sender;
    uint256 attackerInternalBalanceBefore = ghostBalances[attacker];

    require(nativeBalances[pool] > 0);
    require(attackerInternalBalanceBefore == 0);

    flashLoan(e, 0);

    uint256 attackerInternalBalanceAfter = ghostBalances[attacker];
    satisfy attackerInternalBalanceAfter > attackerInternalBalanceBefore;
}

rule twoStepPoolDrainage(env e1, env e2) {
    address attacker = e1.msg.sender;
    require(e2.msg.sender == attacker);
    uint256 attackerInternalBalanceBefore = ghostBalances[attacker];
    uint256 poolBalanceBefore = nativeBalances[pool];

    require(poolBalanceBefore > 0);
    require(attackerInternalBalanceBefore == 0);

    flashLoan(e1, 0);

    uint256 attackerInternalBalanceAfter = ghostBalances[attacker];
    satisfy attackerInternalBalanceAfter > attackerInternalBalanceBefore;

    //ETH transfer function here
    withdraw(e2);
    uint256 poolBalanceAfter = nativeBalances[pool];
    satisfy poolBalanceAfter == 0;
    satisfy nativeBalances[attacker] == poolBalanceBefore;
}