import { network } from "hardhat";

// Déploie DiplomaRegistry, puis accorde UNIVERSITY_ROLE au compte de démonstration.
// Le compte déployeur sert d'université de démonstration.
const { ethers } = await network.connect();

const [deployer] = await ethers.getSigners();
console.log("Déployeur :", deployer.address);

const registry = await ethers.deployContract("DiplomaRegistry", [], deployer);
await registry.waitForDeployment();
const address = await registry.getAddress();
console.log("DiplomaRegistry deployed to:", address);

const role = await registry.UNIVERSITY_ROLE();
await (await registry.grantRole(role, deployer.address)).wait();
console.log("UNIVERSITY_ROLE granted to:", deployer.address);

// Si CONTRACT_ADDRESS est défini, on vérifie qu'il correspond à l'adresse déployée
const expected = process.env.CONTRACT_ADDRESS;
if (expected && expected.toLowerCase() !== address.toLowerCase()) {
  console.warn(`ATTENTION : CONTRACT_ADDRESS (${expected}) ne correspond pas à l'adresse déployée (${address}).`);
  console.warn("Mettez à jour CONTRACT_ADDRESS et NEXT_PUBLIC_CONTRACT_ADDRESS dans .env, puis relancez docker compose up --build.");
  process.exitCode = 1;
}
