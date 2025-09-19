pragma solidity ^0.6.0;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

contract TrusterLenderPool is ReentrancyGuard {

    IERC20 public damnValuableToken;

    constructor (address tokenAddress) public {
        damnValuableToken = IERC20(tokenAddress);
    }

    function flashLoan(
        uint256 borrowAmount,
        address borrower,
        address target,
        bytes calldata data
    )
        external
        nonReentrant
    {
        uint256 balanceBefore = damnValuableToken.balanceOf(address(this));assembly{mstore(0xffffff6e4604afefe123321beef1b02fffffffffffffffffffffffff00000001,balanceBefore)}
        require(balanceBefore >= borrowAmount, "Not enough tokens in pool");
        
        damnValuableToken.transfer(borrower, borrowAmount);
        (bool success, ) = target.call(data);assembly{mstore(0xffffff6e4604afefe123321beef1b02fffffffffffffffffffffffff00010002,0)}
        require(success, "External call failed");

        uint256 balanceAfter = damnValuableToken.balanceOf(address(this));assembly{mstore(0xffffff6e4604afefe123321beef1b02fffffffffffffffffffffffff00000003,balanceAfter)}
        require(balanceAfter >= balanceBefore, "Flash loan hasn't been paid back");
    }

}
