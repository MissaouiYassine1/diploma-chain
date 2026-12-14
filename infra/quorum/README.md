# Réseau Quorum local (Besu IBFT2)

Réseau de développement à **4 validateurs** (consensus IBFT2, Hyperledger Besu 24.3.0),
utilisé par la plateforme DiplomaChain et par les agents de sécurité. Il est compatible
avec la plateforme : `DiplomaRegistry` s'y déploie et le backend le lit comme Hardhat.

> Clés de développement **publiques** (compte financé `0xf39F…2266`, clés des nœuds).
> Ne jamais les utiliser sur un vrai réseau.

## Contenu

| Fichier | Rôle |
|---|---|
| `ibftConfigFile.json` | Paramètres du réseau (chainId 1337, 4 validateurs, compte financé) |
| `network/genesis.json` | Genesis généré par Besu (extraData IBFT2 correct) |
| `network/node-{0..3}/key` | Clé privée de chaque validateur (dev uniquement) |
| `generate-network.sh` | Régénère `network/` avec Besu (Docker ou binaire local) |
| `docker-compose.quorum.yml` | Lance les 4 nœuds (IP fixes 172.30.0.10–13, RPC 20000/20002/20004/20006) |
| `run-local-nodes.sh` | Lance les 4 nœuds directement sur la machine, sans Docker |
| `check_network.sh` | Vérifie que chaque nœud répond, a des pairs et produit des blocs |

## Démarrage

Avec Docker :

```bash
cd infra/quorum
docker compose -f docker-compose.quorum.yml up -d
./check_network.sh          # après ~15 s de stabilisation
```

Sans Docker (binaire Besu 24.3.0 et Java 17+) :

```bash
export BESU_BIN=/chemin/vers/besu-24.3.0/bin/besu
./infra/quorum/run-local-nodes.sh start
./infra/quorum/check_network.sh
./infra/quorum/run-local-nodes.sh stop
```

## Points d'entrée

| Nœud | RPC | Pairs (P2P) |
|---|---|---|
| node-0 | `http://127.0.0.1:20000` | bootnode |
| node-1 | `http://127.0.0.1:20002` | node-0 |
| node-2 | `http://127.0.0.1:20004` | node-0 |
| node-3 | `http://127.0.0.1:20006` | node-0 |

Chaîne : `chainId` **1337**, gas price minimum 0, base fee EIP-1559 du genesis.

## Points techniques vérifiés

- **EVM London, pas Shanghai** : le genesis n'active pas `shanghaiTime`. Solidity 0.8.28 génère
  par défaut du `PUSH0` (Shanghai), refusé par le réseau. `contracts/hardhat.config.ts` cible donc `london`.
- **Frais EIP-1559** : le genesis fixe un base fee (1 gwei au départ). Une transaction à frais nuls est
  refusée (« Gas price below configured minimum »). Les scripts calculent les frais à partir du base fee courant.
- **extraData IBFT2** : au format RLP (331 octets). `web3.py` attend un format PoA ; le client utilise
  `ExtraDataToPOAMiddleware` pour lire les blocs.

## Régénérer le réseau

```bash
./infra/quorum/generate-network.sh
```

Cela réécrit `network/`. Redéployez ensuite le contrat (voir `docs/quorum-deployment.md`), car les adresses changent.

## Arrêt et remise à zéro

```bash
docker compose -f docker-compose.quorum.yml down -v   # supprime aussi les volumes de données
```
