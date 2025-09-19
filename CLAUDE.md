# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Damn Vulnerable DeFi is an educational wargame consisting of smart contract security challenges. Each challenge simulates a vulnerable DeFi protocol that needs to be exploited to pass the test. The project uses a dual testing framework setup with both Hardhat/Buidler (JavaScript) and Foundry (Solidity).

## Commands

### Running Individual Challenges
```bash
# Run a specific challenge (JavaScript/Hardhat)
npm run unstoppable
npm run naive-receiver
npm run truster
npm run side-entrance
npm run the-rewarder
npm run selfie
npm run compromised
npm run puppet

# Run all tests
npm test

# Compile contracts
npm run compile
```

### Foundry Commands
```bash
# Build contracts
forge build

# Run tests (if Solidity tests exist)
forge test

# Run specific test
forge test --match-test <testName>
```

## Architecture

### Challenge Structure
Each challenge follows a consistent pattern:
- **Contract**: `contracts/<challenge-name>/*.sol` - Vulnerable smart contracts
- **Test File**: `test/<challenge-name>/<challenge-name>.challenge.js` - Test scenario setup
- **Exploit**: Tests have an empty `it('Exploit')` block where solutions are implemented

### Key Components

**Testing Framework**
- OpenZeppelin Test Environment and Test Helpers for JavaScript tests
- Mocha test runner with 5000ms timeout
- Each test sets up a scenario, expects an exploit, and validates success conditions

**Contract Organization**
- `DamnValuableToken`: ERC20 token used across multiple challenges
- `DamnValuableTokenSnapshot`: Extended token with snapshot capabilities
- Challenge-specific contracts in subdirectories (e.g., `unstoppable/`, `puppet/`)

**Common Patterns in Challenges**
1. Flash loan implementations (NaiveReceiverLenderPool, UnstoppableLender, TrusterLenderPool)
2. Governance systems (SimpleGovernance)
3. Oracle implementations (TrustfulOracle)
4. NFT exchanges (Exchange, DamnValuableNFT)
5. Reward distribution systems (TheRewarderPool)

## Security Context

All contracts in this repository are intentionally vulnerable for educational purposes. When analyzing or working with these contracts:
- Focus on identifying and understanding vulnerabilities
- Implement exploits only within the test framework
- Never use these patterns in production code
- The goal is to learn secure coding practices by understanding common vulnerabilities

## Development Notes

- Node version `v12.20.0` is recommended for compatibility
- Some challenges may require timeout adjustments in package.json
- Contracts use Solidity 0.6.12 (configured in buidler.config.js)
- Build artifacts are stored in `./build/contracts`
- The project includes Chimera fuzzing setup in the `certora/` directory for formal verification exercises