async function main() {
  const { deployer } = await hd.getNamedAccounts();
  const DiplomaRegistry = await hd.ethers.getContractFactory("DiplomaRegistry");
  const diplomaRegistry = await DiplomaRegistry.deploy({ from: deployer });
  await diplomaRegistry.deployed();

  console.log("DiplomaRegistry deployed to:", diplomaRegistry.address);

  // Set UNIVERSITY_ROLE for the deployer
  const UNIVERSITY_ROLE = await diplomaRegistry.UNIVERSITY_ROLE();
  await diplomaRegistry.grantRole(UNIVERSITY_ROLE, deployer);
  console.log("UNIVERSITY_ROLE granted to:", deployer);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });