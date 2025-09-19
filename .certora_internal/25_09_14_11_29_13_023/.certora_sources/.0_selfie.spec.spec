using SelfiePool as pool;
using DamnValuableTokenSnapshot as token;
using SimpleGovernance as governance;

methods {
    // SimpleGovernance methods
    function governance.getActionDelay() external returns (uint256) envfree;


    // Token methods
    function token.balanceOf(address) external returns (uint256) envfree;
    function token.getBalanceAtLastSnapshot(address) external returns (uint256) envfree;
    function token.getTotalSupplyAtLastSnapshot() external returns (uint256) envfree;
}

// ====================================================================
// GHOST VARIABLES FOR ACTION COUNTER
// ====================================================================

ghost uint256 ghostActionCounter {
    init_state axiom ghostActionCounter == 1;
}

// ====================================================================
// GHOST VARIABLES FOR GOVERNANCE ACTIONS (GovernanceAction struct)
// ====================================================================

// Since Certora cannot directly represent struct mappings, we track each field separately
// This mirrors: mapping(uint256 => GovernanceAction) public actions

// Track receiver address for each action
ghost mapping(uint256 => address) ghostActionReceiver {
    init_state axiom forall uint256 actionId. ghostActionReceiver[actionId] == 0;
}

// Track wei amount for each action
ghost mapping(uint256 => uint256) ghostActionWeiAmount {
    init_state axiom forall uint256 actionId. ghostActionWeiAmount[actionId] == 0;
}

// Track proposed timestamp for each action
ghost mapping(uint256 => uint256) ghostActionProposedAt {
    init_state axiom forall uint256 actionId. ghostActionProposedAt[actionId] == 0;
}

// Track executed timestamp for each action
ghost mapping(uint256 => uint256) ghostActionExecutedAt {
    init_state axiom forall uint256 actionId. ghostActionExecutedAt[actionId] == 0;
}

// Track data length for each action (we can't track full bytes, but length is useful)
ghost mapping(uint256 => uint256) ghostActionDataLength {
    init_state axiom forall uint256 actionId. ghostActionDataLength[actionId] == 0;
}

// ====================================================================
// SLOAD/SSTORE HOOKS FOR ACTION COUNTER
// ====================================================================

hook Sload uint256 value governance.actionCounter {
    require(ghostActionCounter == value);
}

hook Sstore governance.actionCounter uint256 value (uint256 oldValue) {
    require(value == oldValue + 1, "actionCounter must only increment by 1");
    ghostActionCounter = value;
}

// ====================================================================
// SLOAD/SSTORE HOOKS FOR GOVERNANCE ACTIONS
// ====================================================================

// Hook for receiver field access
hook Sload address value governance.actions[KEY uint256 actionId].receiver {
    require(ghostActionReceiver[actionId] == value);
}

hook Sstore governance.actions[KEY uint256 actionId].receiver address value (address oldValue) {
    ghostActionReceiver[actionId] = value;
}

// Hook for weiAmount field access
hook Sload uint256 value governance.actions[KEY uint256 actionId].weiAmount {
    require(ghostActionWeiAmount[actionId] == value);
}

hook Sstore governance.actions[KEY uint256 actionId].weiAmount uint256 value (uint256 oldValue) {
    ghostActionWeiAmount[actionId] = value;
}

// Hook for proposedAt field access
hook Sload uint256 value governance.actions[KEY uint256 actionId].proposedAt {
    require(ghostActionProposedAt[actionId] == value);
}

hook Sstore governance.actions[KEY uint256 actionId].proposedAt uint256 value (uint256 oldValue) {
    ghostActionProposedAt[actionId] = value;
}

// Hook for executedAt field access
hook Sload uint256 value governance.actions[KEY uint256 actionId].executedAt {
    require(ghostActionExecutedAt[actionId] == value);
}

hook Sstore governance.actions[KEY uint256 actionId].executedAt uint256 value (uint256 oldValue) {
    ghostActionExecutedAt[actionId] = value;
}

// After calling flashLoan actionCounter and actions should be the same 
rule actionUnchangedAfterFlashLoan(env e) {
    uint256 poolBalance = token.balanceOf(pool);
    address attacker = e.msg.sender;
    require(attacker != 0);
    require(e.msg.sender == attacker);
    require(poolBalance > 0);
    
    uint256 actionCounterBefore = ghostActionCounter;
    flashLoan(e, poolBalance);
    uint256 actionCounterAfter = ghostActionCounter;

    // expecting this to fail, showing vulnerability
    satisfy actionCounterBefore != actionCounterAfter;
}

rule twoStepPoolDrainage(env e1, env e2) {
      // Setup: Different environments for the two-step attack
      address attacker = e1.msg.sender;
      require(attacker != 0);
      require(e2.msg.sender == attacker);  // Same attacker for both steps

      // Time constraint: Step 2 happens after governance delay
      uint256 delay = governance.getActionDelay();
      require(e2.block.timestamp >= e1.block.timestamp + delay);

      // Initial state: Pool has funds, attacker has none
      uint256 poolInitialBalance = token.balanceOf(pool);
      require(poolInitialBalance > 0);
      require(token.balanceOf(attacker) == 0);

      // Track action counter before flash loan
      uint256 actionIdBefore = ghostActionCounter;

      // STEP 1: Flash loan to gain voting power and queue malicious action
      pool.flashLoan(e1, poolInitialBalance);

      // Verify an action was queued (counter incremented)
      uint256 actionId = assert_uint256(ghostActionCounter - 1);  // The newly queued action
      require(ghostActionCounter > actionIdBefore);

      // Verify the queued action targets the pool
      require(ghostActionReceiver[actionId] == pool);
      require(ghostActionProposedAt[actionId] == e1.block.timestamp);
      require(ghostActionExecutedAt[actionId] == 0);  // Not yet executed

      // STEP 2: Execute the queued action after delay
      governance.executeAction(e2, actionId);

      // Verify exploitation success: Pool drained to attacker
      uint256 poolFinalBalance = token.balanceOf(pool);
      uint256 attackerFinalBalance = token.balanceOf(attacker);

      // The vulnerability exists if we can satisfy these conditions
      satisfy(poolFinalBalance == 0 && attackerFinalBalance == poolInitialBalance);
  }
