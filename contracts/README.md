# Contrats DiplomaRegistry

Projet Hardhat 3 contenant le smart contract `DiplomaRegistry`.

- `npx hardhat compile` : compile le contrat.
- `npx hardhat test` : exécute les tests (`test/DiplomaRegistry.test.js`).
- `npx hardhat run scripts/deploy.js --network localhost` : déploie sur le nœud local.
- `node scripts/export-abi.cjs` : copie l'ABI vers `backend/app/abi/` (à relancer après chaque modification du contrat).

Documentation du contrat : `docs/contract.md`.
