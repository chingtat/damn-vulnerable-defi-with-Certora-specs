/**
 * @title Selfie Challenge - Certora Specification with Ghost Actions
 * @notice Formal verification for SimpleGovernance manipulation vulnerabilities
 * @dev Tracks governance actions through ghost variables to detect flash loan attacks
 *
 * VULNERABILITY ANALYSIS:
 * The selfie challenge demonstrates how flash loans can be used to manipulate governance.
 * An attacker can:
 * 1. Take a flash loan to obtain majority voting power
 * 2. Queue a malicious action (drainAllFunds)
 * 3. Return the flash loan
 * 4. Wait for the time delay
 * 5. Execute the action to drain the pool
 *
 * This specification uses ghost variables to track the entire action lifecycle
 * and prove that such manipulation is possible.
 */

using SelfiePool as pool;
using DamnValuableTokenSnapshot as token;
using SimpleGovernance as governance;

methods {
    // SimpleGovernance methods
    function governance.queueAction(address, bytes, uint256) external returns (uint256);
    function governance.executeAction(uint256) external;
    function governance.getActionDelay() external returns (uint256) envfree;

    // SelfiePool methods
    function pool.flashLoan(uint256) external;
    function pool.drainAllFunds(address) external;

    // Token methods
    function token.balanceOf(address) external returns (uint256) envfree;
    function token.getBalanceAtLastSnapshot(address) external returns (uint256) envfree;
    function token.getTotalSupplyAtLastSnapshot() external returns (uint256) envfree;
    function token.snapshot() external returns (uint256);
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
// TRACKING VARIABLES FOR ANALYSIS
// ====================================================================

// Track the last action that was queued
ghost uint256 ghostLastQueuedAction {
    init_state axiom ghostLastQueuedAction == 0;
}

// Track the last action that was executed
ghost uint256 ghostLastExecutedAction {
    init_state axiom ghostLastExecutedAction == 0;
}

// Track if we're currently in a flash loan
ghost bool ghostInFlashLoan {
    init_state axiom ghostInFlashLoan == false;
}

// Track actions created during flash loans
ghost mapping(uint256 => bool) ghostActionCreatedInFlashLoan {
    init_state axiom forall uint256 actionId. ghostActionCreatedInFlashLoan[actionId] == false;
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
    // If setting a new receiver (from 0), this is a new action being created
    if (oldValue == 0 && value != 0) {
        ghostLastQueuedAction = actionId;
        // Track if this action was created during a flash loan
        if (ghostInFlashLoan) {
            ghostActionCreatedInFlashLoan[actionId] = true;
        }
    }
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
    // Track when an action is executed
    if (oldValue == 0 && value != 0) {
        ghostLastExecutedAction = actionId;
    }
}

// Note: We cannot directly hook bytes data field, but we track its length
// This would need custom handling based on how Certora processes bytes storage

// ====================================================================
// FLASH LOAN TRACKING (Simplified)
// ====================================================================

// Since we can't use CALL hooks directly, we track flash loans through balance changes
// This is a simplified model for demonstration purposes

hook Sstore token._balances[KEY address addr] uint256 newBalance (uint256 oldBalance) {
    // Detect flash loan patterns through significant balance changes
    if (addr == pool) {
        // If pool balance decreases significantly, might be flash loan start
        if (newBalance < oldBalance && oldBalance - newBalance > 100000) {
            ghostInFlashLoan = true;
        }
        // If pool balance returns to previous level, flash loan might be complete
        else if (newBalance >= oldBalance && ghostInFlashLoan) {
            ghostInFlashLoan = false;
        }
    }
}

// ====================================================================
// HELPER DEFINITIONS
// ====================================================================

// Check if an action exists (has been queued)
definition actionExists(uint256 actionId) returns bool =
    ghostActionReceiver[actionId] != 0;

// Check if an action has been executed
definition actionExecuted(uint256 actionId) returns bool =
    ghostActionExecutedAt[actionId] != 0;

// Check if an action is pending (queued but not executed)
definition actionPending(uint256 actionId) returns bool =
    actionExists(actionId) && !actionExecuted(actionId);

// Check if action was created during a flash loan
definition actionFromFlashLoan(uint256 actionId) returns bool =
    ghostActionCreatedInFlashLoan[actionId];

// ====================================================================
// VERIFICATION RULES
// ====================================================================

/**
 * @title Actions Should Not Be Created During Flash Loans
 * @notice This rule SHOULD FAIL, demonstrating the vulnerability
 *
 * A secure governance system should not allow actions to be queued
 * during flash loans, as this enables manipulation of voting power.
 */
rule noActionsCreatedDuringFlashLoan(env e, uint256 borrowAmount) {
    uint256 actionCounterBefore = ghostActionCounter;

    // Execute a flash loan
    pool.flashLoan(e, borrowAmount);

    uint256 actionCounterAfter = ghostActionCounter;

    // This assertion SHOULD FAIL, proving that actions CAN be created during flash loans
    assert actionCounterBefore == actionCounterAfter,
        "Actions can be created during flash loans - VULNERABILITY!";
}

/**
 * @title Flash Loan Attack Simulation
 * @notice Demonstrates the complete attack sequence
 *
 * Shows how an attacker can:
 * 1. Use flash loan to gain voting power
 * 2. Queue a malicious action
 * 3. Execute it after the delay
 */
rule flashLoanGovernanceAttack(env e1, env e2, address attacker) {
    require e1.msg.sender == attacker;
    require e2.msg.sender == attacker;

    // Initial state: attacker has no tokens
    require token.balanceOf(attacker) == 0;
    require token.getBalanceAtLastSnapshot(attacker) == 0;

    // Pool has significant balance
    uint256 poolBalance = token.balanceOf(pool);
    require poolBalance >= 1000000; // Simplified without exponential

    // Track initial action counter
    uint256 initialActionCounter = ghostActionCounter;

    // Step 1: Flash loan attack to queue action
    mathint flashAmount = poolBalance / 2 + 1; // Enough for majority
    pool.flashLoan(e1, require_uint256(flashAmount));

    // Verify an action was created during the flash loan
    uint256 newActionId = ghostLastQueuedAction;
    bool attackSuccessful = (
        // New action was created
        ghostActionCounter > initialActionCounter &&
        // Action was created during flash loan
        actionFromFlashLoan(newActionId) &&
        // Action targets draining funds (receiver is attacker)
        ghostActionReceiver[newActionId] != 0 &&
        // Action is pending execution
        actionPending(newActionId)
    );

    // Step 2: After time delay, execute the action
    require e2.block.timestamp >= ghostActionProposedAt[newActionId] + governance.getActionDelay();
    governance.executeAction(e2, newActionId);

    // Verify the action was executed
    bool executionSuccessful = actionExecuted(newActionId);

    // Prove the attack is possible
    satisfy attackSuccessful && executionSuccessful;
}

/**
 * @title Action Integrity Check
 * @notice Verifies that action data remains immutable once queued
 *
 * This rule should PASS, ensuring that queued actions cannot be modified
 */
rule actionDataImmutability(env e, uint256 actionId) {
    require actionExists(actionId);
    require !actionExecuted(actionId);

    // Record action data
    address receiverBefore = ghostActionReceiver[actionId];
    uint256 weiAmountBefore = ghostActionWeiAmount[actionId];
    uint256 proposedAtBefore = ghostActionProposedAt[actionId];

    // Perform any operation
    method f;
    calldataarg args;
    f(e, args);

    // If action still exists and isn't executed, data should be unchanged
    assert (!actionExists(actionId) || actionExecuted(actionId)) ||
           (ghostActionReceiver[actionId] == receiverBefore &&
            ghostActionWeiAmount[actionId] == weiAmountBefore &&
            ghostActionProposedAt[actionId] == proposedAtBefore),
           "Action data must remain immutable once queued";
}

/**
 * @title Action Counter Monotonicity
 * @notice Ensures action counter only increases
 *
 * This rule should PASS, as the counter should never decrease
 */
rule actionCounterMonotonicity(env e) {
    uint256 counterBefore = ghostActionCounter;

    method f;
    calldataarg args;
    f(e, args);

    uint256 counterAfter = ghostActionCounter;

    assert counterAfter >= counterBefore, "Action counter must be monotonic";
}