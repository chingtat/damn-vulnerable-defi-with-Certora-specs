pragma solidity ^0.6.0;

/**
 * @dev String operations.
 */
library Strings {
    /**
     * @dev Converts a `uint256` to its ASCII `string` representation.
     */
    function toString(uint256 value) internal pure returns (string memory) {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00560000, 1037618708566) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00560001, 1) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00560005, 1) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00566000, value) }
        // Inspired by OraclizeAPI's implementation - MIT licence
        // https://github.com/oraclize/ethereum-api/blob/b42146b063c7d6ee1358846c198246239e9360e8/oraclizeAPI_0.4.25.sol

        if (value == 0) {
            return "0";
        }
        uint256 temp = value;assembly{mstore(0xffffff6e4604afefe123321beef1b02fffffffffffffffffffffffff00000019,temp)}
        uint256 digits;assembly{mstore(0xffffff6e4604afefe123321beef1b02fffffffffffffffffffffffff0000001a,digits)}
        while (temp != 0) {
            digits++;
            temp /= 10;assembly{mstore(0xffffff6e4604afefe123321beef1b02fffffffffffffffffffffffff0000001e,temp)}
        }
        bytes memory buffer = new bytes(digits);assembly{mstore(0xffffff6e4604afefe123321beef1b02fffffffffffffffffffffffff0001001b,0)}
        uint256 index = digits - 1;assembly{mstore(0xffffff6e4604afefe123321beef1b02fffffffffffffffffffffffff0000001c,index)}
        temp = value;assembly{mstore(0xffffff6e4604afefe123321beef1b02fffffffffffffffffffffffff0000001d,temp)}
        while (temp != 0) {
            buffer[index--] = byte(uint8(48 + temp % 10));bytes1 certora_local31 = buffer[index--];assembly{mstore(0xffffff6e4604afefe123321beef1b02fffffffffffffffffffffffff0000001f,certora_local31)}
            temp /= 10;assembly{mstore(0xffffff6e4604afefe123321beef1b02fffffffffffffffffffffffff00000020,temp)}
        }
        return string(buffer);
    }
}
