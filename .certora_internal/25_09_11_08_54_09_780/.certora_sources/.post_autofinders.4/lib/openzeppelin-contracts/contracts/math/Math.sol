pragma solidity ^0.6.0;

/**
 * @dev Standard math utilities missing in the Solidity language.
 */
library Math {
    /**
     * @dev Returns the largest of two numbers.
     */
    function max(uint256 a, uint256 b) internal pure returns (uint256) {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00d60000, 1037618708694) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00d60001, 2) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00d60005, 9) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00d66001, b) }
        return a >= b ? a : b;
    }

    /**
     * @dev Returns the smallest of two numbers.
     */
    function min(uint256 a, uint256 b) internal pure returns (uint256) {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00d70000, 1037618708695) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00d70001, 2) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00d70005, 9) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00d76001, b) }
        return a < b ? a : b;
    }

    /**
     * @dev Returns the average of two numbers. The result is rounded towards
     * zero.
     */
    function average(uint256 a, uint256 b) internal pure returns (uint256) {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00d80000, 1037618708696) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00d80001, 2) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00d80005, 9) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00d86001, b) }
        // (a + b) / 2 can overflow, so we distribute
        return (a / 2) + (b / 2) + ((a % 2 + b % 2) / 2);
    }
}
