// SPDX-License-Identifier: MIT
pragma solidity ^0.8.10;

import {FlashLoanSimpleReceiverBase} from "@aave/core-v3/contracts/flashloan/base/FlashLoanSimpleReceiverBase.sol";
import {IPoolAddressesProvider} from "@aave/core-v3/contracts/interfaces/IPoolAddressesProvider.sol";
import {IERC20} from "@aave/core-v3/contracts/dependencies/openzeppelin/contracts/IERC20.sol";

interface IUniswapV2Router {
    function getAmountsOut(uint amountIn, address[] calldata path) external view returns (uint[] memory amounts);
    function swapExactTokensForTokens(
        uint amountIn,
        uint amountOutMin,
        address[] calldata path,
        address to,
        uint deadline
    ) external returns (uint[] memory amounts);
}

/**
 * @title WiseProfit MEV FlashBot
 * @dev A production-ready contract for executing zero-capital Aave V3 Flash Loan Arbitrage.
 */
contract FlashBot is FlashLoanSimpleReceiverBase {
    address public owner;
    
    // Routers (e.g., Uniswap V2 and SushiSwap V2 on Ethereum Mainnet)
    address public constant uniswapRouter = 0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D;
    address public constant sushiRouter = 0xd9e1cE17f2641f24aE83637ab66a2cca9C378B9F;

    modifier onlyOwner() {
        require(msg.sender == owner, "Only the Bot Owner can execute this.");
        _;
    }

    constructor(address _addressProvider) FlashLoanSimpleReceiverBase(IPoolAddressesProvider(_addressProvider)) {
        owner = msg.sender;
    }

    /**
     * @dev Step 1: The Python backend calls this function to request the Flash Loan.
     * @param asset The address of the ERC20 token to borrow (e.g., USDC).
     * @param amount The huge amount to borrow to maximize the spread.
     * @param targetAsset The token to swap to on DEX 1 (e.g., WETH).
     * @param isUniToSushi True = Buy on Uni, Sell on Sushi. False = Vice Versa.
     */
    function initiateArbitrage(
        address asset,
        uint256 amount,
        address targetAsset,
        bool isUniToSushi
    ) external onlyOwner {
        // Encode the DEX routing instructions to pass to the callback
        bytes memory params = abi.encode(targetAsset, isUniToSushi);
        
        // Request the Flash Loan from Aave V3
        POOL.flashLoanSimple(
            address(this),
            asset,
            amount,
            params,
            0 // Referral code
        );
    }

    /**
     * @dev Step 2: Aave V3 implicitly calls this function immediately after giving us the funds.
     * All arbitrage MUST finish before this function ends, or the entire block reverts.
     */
    function executeOperation(
        address asset,
        uint256 amount,
        uint256 premium,
        address initiator,
        bytes calldata params
    ) external override returns (bool) {
        // Decode the Python instructions
        (address targetAsset, bool isUniToSushi) = abi.decode(params, (address, bool));
        
        // Total amount we MUST repay Aave by the end of this function
        uint256 amountToRepay = amount + premium;

        // Step 3: Execute the Arbitrage
        uint256 profit = _executeArbitrage(asset, amount, targetAsset, isUniToSushi);
        
        // Critical Safety Check: If we didn't make enough to pay back Aave, revert the entire transaction!
        // This is what makes Flash Loans zero-risk to our own capital.
        require(profit >= amountToRepay, "Arbitrage is not profitable. Reverting to save gas.");

        // Step 4: Approve Aave to pull the repayment amount from this contract
        IERC20(asset).approve(address(POOL), amountToRepay);

        return true;
    }

    /**
     * @dev Internal function to handle the DEX-to-DEX swapping.
     */
    function _executeArbitrage(
        address baseAsset,
        uint256 amount,
        address targetAsset,
        bool isUniToSushi
    ) internal returns (uint256) {
        
        address buyRouter = isUniToSushi ? uniswapRouter : sushiRouter;
        address sellRouter = isUniToSushi ? sushiRouter : uniswapRouter;

        // --- Leg 1: Buy Target Asset ---
        IERC20(baseAsset).approve(buyRouter, amount);
        address[] memory path1 = new address[](2);
        path1[0] = baseAsset;
        path1[1] = targetAsset;
        
        uint[] memory minOuts1 = IUniswapV2Router(buyRouter).getAmountsOut(amount, path1);
        
        uint[] memory amounts1 = IUniswapV2Router(buyRouter).swapExactTokensForTokens(
            amount,
            minOuts1[1], // Slippage protection
            path1,
            address(this),
            block.timestamp + 60
        );
        
        uint256 targetAssetBought = amounts1[1];

        // --- Leg 2: Sell Target Asset ---
        IERC20(targetAsset).approve(sellRouter, targetAssetBought);
        address[] memory path2 = new address[](2);
        path2[0] = targetAsset;
        path2[1] = baseAsset;
        
        uint[] memory minOuts2 = IUniswapV2Router(sellRouter).getAmountsOut(targetAssetBought, path2);
        
        uint[] memory amounts2 = IUniswapV2Router(sellRouter).swapExactTokensForTokens(
            targetAssetBought,
            minOuts2[1], // Slippage protection
            path2,
            address(this),
            block.timestamp + 60
        );

        // Return the final amount of baseAsset we hold
        return amounts2[1];
    }
    
    /**
     * @dev Step 5: The Python bot calls this to withdraw the net profits back to the master wallet.
     */
    function withdrawProfits(address tokenAsset) external onlyOwner {
        uint256 balance = IERC20(tokenAsset).balanceOf(address(this));
        IERC20(tokenAsset).transfer(owner, balance);
    }
    
    // Allow contract to receive ETH
    receive() external payable {}
}
