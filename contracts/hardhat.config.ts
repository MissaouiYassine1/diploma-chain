import { defineConfig } from "hardhat/config";
import hardhatEthers from "@nomicfoundation/hardhat-ethers";

export default defineConfig({
  plugins: [hardhatEthers],
  solidity: {
    version: "0.8.28",
  },
  networks: {
    // Réseau éphémère intégré à Hardhat, utilisé par `npx hardhat test`
    hardhat: {
      type: "edr-simulated",
      chainType: "l1",
    },
    // Nœud Hardhat lancé séparément (`npx hardhat node`), ou service "chain" de Docker
    localhost: {
      type: "http",
      chainType: "l1",
      url: process.env.LOCAL_RPC_URL || "http://127.0.0.1:8545",
    },
    // Réseau Quorum local IBFT2 (4 nœuds), généré par quorum-dev-quickstart
    quorum: {
      type: "http",
      chainType: "l2",
      url: process.env.QUORUM_RPC_URL || "http://127.0.0.1:20000",
      gasPrice: 0,
      accounts: process.env.QUORUM_DEPLOYER_PRIVATE_KEY ? [process.env.QUORUM_DEPLOYER_PRIVATE_KEY] : [],
    },
    // Réseau de test public. La clé ne doit jamais être écrite dans ce fichier.
    sepolia: {
      type: "http",
      chainType: "l1",
      url: process.env.SEPOLIA_RPC_URL || "https://ethereum-sepolia-rpc.publicnode.com",
      accounts: process.env.DEPLOYER_PRIVATE_KEY ? [process.env.DEPLOYER_PRIVATE_KEY] : [],
    },
  },
});
