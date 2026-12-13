# Déploiement

## Local (Docker)

Voir le README : `docker compose down && docker compose up --build`.

Le service `deploy` déploie `DiplomaRegistry` sur le nœud `chain`, accorde `UNIVERSITY_ROLE` au compte déployeur, et compare l'adresse obtenue à `CONTRACT_ADDRESS`.

## Sepolia (étape manuelle)

Cette étape est réalisée par l'étudiant, avec un compte de test sans fonds réels.

1. Obtenez une clé RPC Sepolia auprès d'un fournisseur de votre choix (vérifiez son quota et sa documentation).
2. Dans `.env` (jamais committé) : `SEPOLIA_RPC_URL=...` et `DEPLOYER_PRIVATE_KEY=...` (clé d'un compte de test).
3. Depuis `contracts/` : `npx hardhat run scripts/deploy.js --network sepolia`.
4. Notez l'adresse affichée dans `CONTRACT_ADDRESS` et `NEXT_PUBLIC_CONTRACT_ADDRESS` (`.env`), et `NEXT_PUBLIC_CHAIN_ID=11155111`.
5. Consultez le contrat sur https://sepolia.etherscan.io et ajoutez l'adresse au README.
