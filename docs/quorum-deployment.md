# Différences Hardhat vs Quorum

## Réseau de développement local

| Aspect | Hardhat (Local) | Quorum (IBFT2) |
|--------|-----------------|----------------|
| **Client** | `http://127.0.0.1:8545` | 4 nœuds Besu sur ports `20000`, `20002`, `20004`, `20006` |
| **Consensus** | Preuve de travail éphémère | IBFT2 (Byzantine Fault Tolerant) |
| **Finalité** | Instantanée (bloc suivant) | Immédiate une fois le bloc produit par tous les_VALIDATORS |
| **Reorg** | Possibles si plusieurs blocs au même numéro | Impossible avec IBFT2 (tous les_VALIDATORS signent le même bloc) |
| **Gas price** | 0 (réseau simulé) | Doit être défini (ex: `gasPrice: 0` en Hardhat) |
| **Déploiement** | `npx hardhat run --network localhost` | `npx hardhat run --network quorum` |
| **Compte déployeur** | Clé depuis `.env.example` | Clé depuis `.env.quorum.example` |

## Déploiement sur Quorum

1. S'assurer que le réseau Quorum est en cours d'exécution :
   ```bash
   cd infra/quorum
   docker compose -f docker-compose.quorum.yml up -d
   ```
2. Déployer le contrat :
   ```bash
   cd contracts
   QUORUM_RPC_URL=http://localhost:20000 QUORUM_DEPLOYER_PRIVATE_KEY=<key> npx hardhat run scripts/deploy.js --network quorum
   ```
3. Noter l'adresse du contrat dans `infra/quorum/README.md`.

## Points d'entrée RPC

Les 4 nœuds exposent des points de terminaison RPC sur les ports suivants :

| Node | URL RPC |
|------|---------|
| Node 0 | `http://localhost:20000` |
| Node 1 | `http://localhost:20002` |
| Node 2 | `http://localhost:20004` |
| Node 3 | `http://localhost:20006` |