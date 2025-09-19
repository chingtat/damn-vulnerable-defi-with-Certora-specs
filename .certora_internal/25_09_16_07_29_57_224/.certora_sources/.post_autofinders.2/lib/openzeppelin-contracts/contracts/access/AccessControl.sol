pragma solidity ^0.6.0;

import "../utils/EnumerableSet.sol";
import "../utils/Address.sol";
import "../GSN/Context.sol";

/**
 * @dev Contract module that allows children to implement role-based access
 * control mechanisms.
 *
 * Roles are referred to by their `bytes32` identifier. These should be exposed
 * in the external API and be unique. The best way to achieve this is by
 * using `public constant` hash digests:
 *
 * ```
 * bytes32 public constant MY_ROLE = keccak256("MY_ROLE");
 * ```
 *
 * Roles can be used to represent a set of permissions. To restrict access to a
 * function call, use {hasRole}:
 *
 * ```
 * function foo() public {
 *     require(hasRole(MY_ROLE, _msgSender()));
 *     ...
 * }
 * ```
 *
 * Roles can be granted and revoked dynamically via the {grantRole} and
 * {revokeRole} functions. Each role has an associated admin role, and only
 * accounts that have a role's admin role can call {grantRole} and {revokeRole}.
 *
 * By default, the admin role for all roles is `DEFAULT_ADMIN_ROLE`, which means
 * that only accounts with this role will be able to grant or revoke other
 * roles. More complex role relationships can be created by using
 * {_setRoleAdmin}.
 */
abstract contract AccessControl is Context {
    using EnumerableSet for EnumerableSet.AddressSet;
    using Address for address;

    struct RoleData {
        EnumerableSet.AddressSet members;
        bytes32 adminRole;
    }

    mapping (bytes32 => RoleData) private _roles;

    bytes32 public constant DEFAULT_ADMIN_ROLE = 0x00;

    /**
     * @dev Emitted when `account` is granted `role`.
     *
     * `sender` is the account that originated the contract call, an admin role
     * bearer except when using {_setupRole}.
     */
    event RoleGranted(bytes32 indexed role, address indexed account, address indexed sender);

    /**
     * @dev Emitted when `account` is revoked `role`.
     *
     * `sender` is the account that originated the contract call:
     *   - if using `revokeRole`, it is the admin role bearer
     *   - if using `renounceRole`, it is the role bearer (i.e. `account`)
     */
    event RoleRevoked(bytes32 indexed role, address indexed account, address indexed sender);

    /**
     * @dev Returns `true` if `account` has been granted `role`.
     */
    function hasRole(bytes32 role, address account) public view returns (bool) {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00bd0000, 1037618708669) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00bd0001, 2) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00bd0005, 9) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00bd6001, account) }
        return _roles[role].members.contains(account);
    }

    /**
     * @dev Returns the number of accounts that have `role`. Can be used
     * together with {getRoleMember} to enumerate all bearers of a role.
     */
    function getRoleMemberCount(bytes32 role) public view returns (uint256) {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00bc0000, 1037618708668) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00bc0001, 1) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00bc0005, 1) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00bc6000, role) }
        return _roles[role].members.length();
    }

    /**
     * @dev Returns one of the accounts that have `role`. `index` must be a
     * value between 0 and {getRoleMemberCount}, non-inclusive.
     *
     * Role bearers are not sorted in any particular way, and their ordering may
     * change at any point.
     *
     * WARNING: When using {getRoleMember} and {getRoleMemberCount}, make sure
     * you perform all queries on the same block. See the following
     * https://forum.openzeppelin.com/t/iterating-over-elements-on-enumerableset-in-openzeppelin-contracts/2296[forum post]
     * for more information.
     */
    function getRoleMember(bytes32 role, uint256 index) public view returns (address) {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00bf0000, 1037618708671) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00bf0001, 2) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00bf0005, 9) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00bf6001, index) }
        return _roles[role].members.at(index);
    }

    /**
     * @dev Returns the admin role that controls `role`. See {grantRole} and
     * {revokeRole}.
     *
     * To change a role's admin, use {_setRoleAdmin}.
     */
    function getRoleAdmin(bytes32 role) public view returns (bytes32) {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00b80000, 1037618708664) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00b80001, 1) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00b80005, 1) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00b86000, role) }
        return _roles[role].adminRole;
    }

    /**
     * @dev Grants `role` to `account`.
     *
     * If `account` had not been already granted `role`, emits a {RoleGranted}
     * event.
     *
     * Requirements:
     *
     * - the caller must have ``role``'s admin role.
     */
    function grantRole(bytes32 role, address account) public virtual {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c00000, 1037618708672) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c00001, 2) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c00005, 9) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c06001, account) }
        require(hasRole(_roles[role].adminRole, _msgSender()), "AccessControl: sender must be an admin to grant");

        _grantRole(role, account);
    }

    /**
     * @dev Revokes `role` from `account`.
     *
     * If `account` had been granted `role`, emits a {RoleRevoked} event.
     *
     * Requirements:
     *
     * - the caller must have ``role``'s admin role.
     */
    function revokeRole(bytes32 role, address account) public virtual {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c20000, 1037618708674) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c20001, 2) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c20005, 9) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c26001, account) }
        require(hasRole(_roles[role].adminRole, _msgSender()), "AccessControl: sender must be an admin to revoke");

        _revokeRole(role, account);
    }

    /**
     * @dev Revokes `role` from the calling account.
     *
     * Roles are often managed via {grantRole} and {revokeRole}: this function's
     * purpose is to provide a mechanism for accounts to lose their privileges
     * if they are compromised (such as when a trusted device is misplaced).
     *
     * If the calling account had been granted `role`, emits a {RoleRevoked}
     * event.
     *
     * Requirements:
     *
     * - the caller must be `account`.
     */
    function renounceRole(bytes32 role, address account) public virtual {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c10000, 1037618708673) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c10001, 2) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c10005, 9) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c16001, account) }
        require(account == _msgSender(), "AccessControl: can only renounce roles for self");

        _revokeRole(role, account);
    }

    /**
     * @dev Grants `role` to `account`.
     *
     * If `account` had not been already granted `role`, emits a {RoleGranted}
     * event. Note that unlike {grantRole}, this function doesn't perform any
     * checks on the calling account.
     *
     * [WARNING]
     * ====
     * This function should only be called from the constructor when setting
     * up the initial roles for the system.
     *
     * Using this function in any other way is effectively circumventing the admin
     * system imposed by {AccessControl}.
     * ====
     */
    function _setupRole(bytes32 role, address account) internal virtual {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c50000, 1037618708677) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c50001, 2) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c50005, 9) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c56001, account) }
        _grantRole(role, account);
    }

    /**
     * @dev Sets `adminRole` as ``role``'s admin role.
     */
    function _setRoleAdmin(bytes32 role, bytes32 adminRole) internal virtual {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c60000, 1037618708678) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c60001, 2) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c60005, 9) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c66001, adminRole) }
        _roles[role].adminRole = adminRole;
    }

    function _grantRole(bytes32 role, address account) private {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c70000, 1037618708679) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c70001, 2) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c70005, 9) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c76001, account) }
        if (_roles[role].members.add(account)) {
            emit RoleGranted(role, account, _msgSender());
        }
    }

    function _revokeRole(bytes32 role, address account) private {assembly { mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c80000, 1037618708680) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c80001, 2) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c80005, 9) mstore(0xffffff6e4604afefe123321beef1b01fffffffffffffffffffffffff00c86001, account) }
        if (_roles[role].members.remove(account)) {
            emit RoleRevoked(role, account, _msgSender());
        }
    }
}
