#!/bin/bash

# Enhanced Certora Specification Runner for The Rewarder Pool
# This script runs the improved specification with ghost variables and Sload/Sstore hooks

echo "=================================="
echo "Running Enhanced Certora Specification"
echo "=================================="

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Specification Features:${NC}"
echo "✓ Ghost variables for all token balances"
echo "✓ Sload/Sstore hooks for automatic tracking"
echo "✓ Balance change forensics"
echo "✓ Flash loan pattern detection"
echo "✓ Comprehensive invariants"
echo ""

# Set CERTORAKEY if not already set
if [ -z "$CERTORAKEY" ]; then
    echo -e "${RED}Error: CERTORAKEY environment variable not set${NC}"
    echo "Please set your Certora API key:"
    echo "export CERTORAKEY=your-api-key-here"
    exit 1
fi

echo -e "${GREEN}Running verification...${NC}"

# Run the enhanced specification
certoraRun certora/config/the-rewarder-enhanced.conf \
    --msg "Enhanced verification with ghost variables" \
    --rule proveFairnessViolationExists \
    --optimistic_loop \
    --loop_iter 3 \
    --multi_assert_check false

# Check exit status
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Verification completed successfully${NC}"
else
    echo -e "${RED}✗ Verification failed or found violations${NC}"
fi

echo ""
echo "=================================="
echo "Key Improvements in This Specification:"
echo "=================================="
echo "1. Ghost Variables: Track all token balances without external calls"
echo "2. Sload/Sstore Hooks: Automatic synchronization with contract state"
echo "3. Balance Changes: Track net changes for flash loan detection"
echo "4. Invariants: Ensure balance consistency and conservation"
echo "5. Pattern Detection: Identify flash loan exploitation attempts"