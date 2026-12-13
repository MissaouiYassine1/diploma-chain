pragma solidity ^0.8.24;

contract Minimal {
    uint256 public counter;
    
    constructor() {
        counter = 1;
    }
    
    function increment() external {
        counter += 1;
    }
}