pragma solidity ^0.6.0;

import "../math/SafeMath.sol";

/**
 * @title Counters
 * @author Matt Condon (@shrugs)
 * @dev Provides counters that can only be incremented or decremented by one. This can be used e.g. to track the number
 * of elements in a mapping, issuing ERC721 ids, or counting request ids.
 *
 * Include with `using Counters for Counters.Counter;`
 * Since it is not possible to overflow a 256 bit integer with increments of one, `increment` can skip the {SafeMath}
 * overflow check, thereby saving gas. This does assume however correct usage, in that the underlying `_value` is never
 * directly accessed.
 */
library Counters {
    using SafeMath for uint256;

    struct Counter {
        // This variable should never be directly accessed by users of the library: interactions must be restricted to
        // the library's function. As of Solidity v0.5.2, this cannot be enforced, though there is a proposal to add
        // this feature: see https://github.com/ethereum/solidity/issues/4637
        uint256 _value; // default: 0
    }

    function current(Counter storage counter) internal view returns (uint256) {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00790000, 1037618708601) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00790001, 1) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00790005, 1) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00796000, counter_slot) }
        return counter._value;
    }

    function increment(Counter storage counter) internal {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff007a0000, 1037618708602) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff007a0001, 1) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff007a0005, 1) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff007a6000, counter_slot) }
        // The {SafeMath} overflow check can be skipped here, see the comment at the top
        counter._value += 1;uint256 certora_local26 = counter._value;assembly{mstore(0xffffff6e4604afefe123321beef1b02fffffffffffffffffffffffff0000001a,certora_local26)}
    }

    function decrement(Counter storage counter) internal {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff007b0000, 1037618708603) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff007b0001, 1) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff007b0005, 1) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff007b6000, counter_slot) }
        counter._value = counter._value.sub(1);uint256 certora_local27 = counter._value;assembly{mstore(0xffffff6e4604afefe123321beef1b02fffffffffffffffffffffffff0000001b,certora_local27)}
    }
}
