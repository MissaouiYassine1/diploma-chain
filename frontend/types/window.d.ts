import type { Eip1193Provider } from "ethers";

// MetaMask injecte window.ethereum dans le navigateur.
export {};

declare global {
  interface Window {
    ethereum?: Eip1193Provider;
  }
}
