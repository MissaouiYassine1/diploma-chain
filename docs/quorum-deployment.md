# Déploiement de DiplomaChain sur Quorum (Besu IBFT2)

La plateforme est la même que sur Hardhat : même contrat `DiplomaRegistry`, même backend,
même règles de statut. Seul le réseau change (`chainId` 1337, IBFT2 à 4 validateurs).

## 1. Démarrer le réseau

Voir [`infra/quorum/README.md`](../infra/quorum/README.md) (Docker ou `run-local-nodes.sh`).

## 2. Déployer le contrat

Avec Hardhat (config `quorum` dans `contracts/hardhat.config.ts`, EVM London) :

```bash
cd contracts
npm ci
QUORUM_RPC_URL=http://127.0.0.1:20000 \
QUORUM_DEPLOYER_PRIVATE_KEY=0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80 \
npx hardhat run scripts/deploy.js --network quorum
```

La clé ci-dessus est la clé de dev du compte financé dans le genesis, sans valeur réelle.
Notez l'adresse affichée (`DiplomaRegistry deployed to: 0x…`).

## 3. Configurer le backend et le frontend

Backend (depuis la racine) :

```bash
export NETWORK=quorum
export RPC_URL=http://127.0.0.1:20000
export CONTRACT_ADDRESS=0x…          # adresse déployée
uvicorn backend.app.main:app --port 8000
```

Frontend : `NEXT_PUBLIC_CHAIN_ID=1337`, `NEXT_PUBLIC_CONTRACT_ADDRESS=0x…`, puis `npm run dev`.

MetaMask : ajouter un réseau RPC `http://127.0.0.1:20000`, chainId `1337`, symbole `ETH`,
puis importer la clé de dev ci-dessus pour émettre et révoquer.

## 4. Vérifier le scénario complet

```bash
export QUORUM_RPC_URL=http://127.0.0.1:20000 CONTRACT_ADDRESS=0x… \
       QUORUM_DEPLOYER_PRIVATE_KEY=0xac09…ff80
python backend/scripts/quorum_e2e.py --out agents/data/quorum_e2e.json
```

Pour chaque transaction (chaque `issueDiploma` et `revokeDiploma`), le JSON contient `gas_used` (`gasUsed` du reçu), `gas_limit`, `effective_gas_price_wei` et `cost_wei`. Le bloc `gas` donne le minimum, la moyenne et le maximum par fonction. Le gas est mesuré sur le réseau réel, pas estimé.


Le script émet 5 diplômes (4 authentiques et 1 qu'il révoque ensuite), puis vérifie 7 cas (authentique, révoqué, falsifié, inconnu).
Il échoue si le contrat contient déjà `DIP-2026-0001` : déployez un contrat neuf.

## Limites

- Le contrat n'est pas audité. Le réseau est local et ne convient pas à de vraies données.
- Les adresses changent à chaque déploiement, et `NEXT_PUBLIC_*` est figé au build du frontend.
