import { defineConfig } from "hardhat/config";

export default defineConfig({
  solidity: "0.8.39",
  defaultNetwork: "hardhat",
  networks: {
    hardhat: {
      chainId: 31337,
      type: "edr-simulated",
    },
    sepolia: {
      url: process.env.SEPOLIA_RPC_URL || "https://rpc.sepolia.dev",
      chainId: 11155111,
      accounts: process.env.DEPLOYER_PRIVATE_KEY ? [process.env.DEPLOYER_PRIVATE_KEY] : [],
      type: "http",
    },
    localhost: {
      url: "http://127.0.0.1:8545",
    },
  },
});
