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

    require(nativeBalances[currentContract] > 0);
    require(attackerInternalBalanceBefore == 0);

    flashLoan(e, 0);

    uint256 attackerInternalBalanceAfter = ghostBalances[attacker];
    satisfy attackerInternalBalanceAfter > attackerInternalBalanceBefore;
}

//rule twoStepPoolDrainage(env e1, env e2) {}