# DiplomaChain

[![CI](https://github.com/MissaouiYassine1/diploma-chain/actions/workflows/ci.yml/badge.svg)](https://github.com/MissaouiYassine1/diploma-chain/actions/workflows/ci.yml)

Vérification d'authenticité de diplômes par blockchain (projet pédagogique).

Une université enregistre l'**empreinte SHA-256** d'un diplôme dans un smart contract Ethereum. Un employeur dépose ensuite le PDF et obtient immédiatement son statut : **authentique**, **falsifié**, **révoqué** ou **inconnu**, sans avoir à contacter l'université.

Seule l'empreinte est publiée. Le PDF et les données personnelles ne quittent jamais l'environnement de l'université.

> ⚠️ Projet pédagogique. Ne l'utilisez ni avec de vraies données de diplômes, ni sur le réseau principal d'Ethereum.

---

## Sommaire

1. [Fonctionnement](#fonctionnement)
2. [Structure du dépôt](#structure-du-dépôt)
3. [Démarrage rapide (Docker)](#démarrage-rapide-docker)
4. [Configurer MetaMask](#configurer-metamask)
5. [Utiliser l'application](#utiliser-lapplication)
6. [Lancer sans Docker](#lancer-sans-docker)
7. [API REST](#api-rest)
8. [Configuration (variables d'environnement)](#configuration-variables-denvironnement)
9. [Tests, lint et CI](#tests-lint-et-ci)
10. [Déploiement sur Sepolia](#déploiement-sur-sepolia)
11. [Dépannage](#dépannage)
12. [Sécurité et limites](#sécurité-et-limites)
13. [Documentation détaillée](#documentation-détaillée)

---

## Fonctionnement

```
Université ──MetaMask──▶ Frontend (Next.js) ──signature──▶ DiplomaRegistry (Ethereum)
                              │                                   ▲
                              │ HTTP/JSON                         │ lecture seule
                              ▼                                   │
                         Backend (FastAPI) ───────────────────────┘
                         (calcul SHA-256, statut)
```

| Composant | Dossier | Rôle |
|---|---|---|
| **Contrat** | `contracts/` | `DiplomaRegistry` (Solidity 0.8.28, Hardhat 3, OpenZeppelin `AccessControl`). Stocke empreinte, émetteur, date et statut de révocation. |
| **Backend** | `backend/` | API FastAPI : calcule le SHA-256 d'un PDF, lit la blockchain (web3.py) et applique les règles de statut. Ne détient **aucune clé privée**. |
| **Frontend** | `frontend/` | Next.js 16 / React 19 / Tailwind 4. Pages d'émission, de vérification et de révocation. Les transactions sont signées dans **MetaMask** (ethers v6). |

### Règles de statut

Elles sont appliquées dans cet ordre (`backend/app/verification.py`) :

| Ordre | Condition | Statut |
|---|---|---|
| 1 | Diplôme absent du registre | `inconnu` |
| 2 | Diplôme révoqué | `revoque` (prioritaire sur l'empreinte) |
| 3 | Empreinte du PDF ≠ empreinte enregistrée | `falsifie` |
| 4 | Sinon | `authentique` |

### Rôles dans le contrat

- **Émettre** (`issueDiploma`) : réservé aux comptes ayant `UNIVERSITY_ROLE`.
- **Révoquer** (`revokeDiploma`) : réservé au compte qui a émis le diplôme.
- **Lire** (`getDiploma`) : public, ne revert jamais pour un diplôme inconnu.
- Le déployeur reçoit `DEFAULT_ADMIN_ROLE` et peut accorder `UNIVERSITY_ROLE` à d'autres comptes.

---

## Structure du dépôt

```
diploma-chain/
├── contracts/             # Smart contract (Hardhat 3)
│   ├── contracts/DiplomaRegistry.sol
│   ├── test/DiplomaRegistry.test.js
│   └── scripts/           # deploy.js, export-abi.cjs
├── backend/               # API FastAPI (Python 3.12)
│   ├── app/               # main, chain, hashing, schemas, verification, abi/
│   ├── core/config.py     # lecture des variables d'environnement
│   ├── tests/             # tests unitaires + tests d'intégration (marqueur "integration")
│   └── scripts/           # generate_samples.py, bench.py
├── frontend/              # Interface Next.js
│   ├── app/               # pages : /, /issue, /verify, /revoke
│   ├── components/        # Notice, classes partagées
│   ├── lib/               # api.ts (backend), contract.ts (MetaMask), status.ts
│   └── tests/             # Vitest
├── agents/                # agents de sécurité LangGraph (attaquant, défenseur, contrôleur)
├── infra/quorum/          # réseau Quorum (Besu IBFT2) : compose, genesis, scripts
├── notebooks/             # security_analysis.ipynb : données et analyse
├── scripts/hashchain_demo.py   # démo pédagogique : chaîne de hachage en 30 lignes
├── docs/                  # documentation détaillée (API, contrat, sécurité…)
├── docker-compose.yml     # nœud + déploiement + backend + frontend
├── Makefile               # raccourcis (Linux/macOS)
├── .env.example           # modèle de configuration
└── .github/workflows/ci.yml
```

---

## Démarrage rapide (Docker)

### Prérequis

- **Docker** (Docker Desktop sous Windows/macOS, avec WSL2 sous Windows) et Docker Compose v2.
- **MetaMask** dans votre navigateur (uniquement pour émettre et révoquer).

### Lancement

Depuis la racine du projet :

```bash
# 1. Créer le fichier de configuration (une seule fois)
cp .env.example .env            # PowerShell : Copy-Item .env.example .env

# 2. Lancer toute la stack
docker compose down
docker compose up --build
```

Le premier lancement prend plusieurs minutes (téléchargement des images, installation des dépendances). Quand le service `deploy` termine, il affiche :

```
DiplomaRegistry deployed to: 0x5FbDB2315678afecb367f032d93F642f64180aa3
UNIVERSITY_ROLE granted to: 0xf39F...
```

| Service | URL | Description |
|---|---|---|
| Frontend | http://localhost:3000 | Interface (émettre, vérifier, révoquer) |
| Backend | http://localhost:8000 | API REST |
| Swagger | http://localhost:8000/docs | Documentation interactive de l'API |
| Nœud Hardhat | http://localhost:8545 | JSON-RPC du réseau local |

Pour arrêter : `docker compose down` (ou `make down`). Pour repartir de zéro : `make clean`.

> **Important.** Relancez toujours `docker compose down` avant `up`. Le nœud Hardhat est éphémère : sans cela, le contrat n'est pas redéployé sur une chaîne vide et l'adresse peut ne plus correspondre.

Si le service `deploy` signale une adresse différente de `CONTRACT_ADDRESS`, copiez l'adresse affichée dans `.env` (**deux** variables : `CONTRACT_ADDRESS` et `NEXT_PUBLIC_CONTRACT_ADDRESS`), puis relancez `docker compose up --build`. Les variables `NEXT_PUBLIC_*` sont figées dans le JavaScript au moment du build.

---

## Configurer MetaMask

1. **Ajouter le réseau local** : URL RPC `http://127.0.0.1:8545`, identifiant de chaîne `31337`, symbole `ETH`.
2. **Importer le compte université** : le premier compte du nœud Hardhat est le déployeur, il a le rôle d'université. Sa clé privée est affichée dans `docker compose logs chain` ; c'est la clé publique bien connue de Hardhat :
   ```
   0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80
   ```
   > Cette clé est **publique** et ne vaut que sur un réseau local. Ne l'utilisez jamais sur un vrai réseau.
3. Sélectionnez ce réseau et ce compte dans MetaMask avant d'émettre ou de révoquer.

La vérification (`/verify`) n'a **pas** besoin de MetaMask.

---

## Utiliser l'application

1. **Émettre** (`/issue`) : saisissez un identifiant pseudonymisé (ex. `DIP-2026-0001`) et choisissez le PDF. Le backend calcule l'empreinte, puis MetaMask vous demande de signer la transaction `issueDiploma`.
2. **Vérifier** (`/verify`) : saisissez l'identifiant et déposez le PDF. Le statut s'affiche avec l'empreinte calculée, l'empreinte enregistrée, l'émetteur et la date.
3. **Révoquer** (`/revoke`) : saisissez l'identifiant ; seul le compte émetteur peut signer. Une nouvelle vérification renvoie alors `revoque`.

Pour tester la détection de falsification, émettez un PDF, puis vérifiez **une version modifiée** (même un seul caractère) avec le même identifiant : le statut sera `falsifie`.

Un jeu de test (10 diplômes fictifs et 10 falsifications) peut être généré avec :

```bash
cd backend && python scripts/generate_samples.py   # écrit dans backend/samples/
```

---

## Lancer sans Docker

Prérequis : **Node.js 22**, **Python 3.12**, MetaMask.

Ouvrez quatre terminaux depuis la racine.

**1. Nœud blockchain local**

```bash
cd contracts
npm ci
npx hardhat node                 # écoute sur http://127.0.0.1:8545
```

**2. Déploiement du contrat** (nouveau terminal)

```bash
cd contracts
npx hardhat run scripts/deploy.js --network localhost
# note l'adresse affichée ("DiplomaRegistry deployed to: 0x...")
```

**3. Backend**

```bash
python -m venv .venv && source .venv/bin/activate     # Windows : .venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt

export RPC_URL=http://127.0.0.1:8545                  # PowerShell : $env:RPC_URL="..."
export CONTRACT_ADDRESS=0x5FbDB2315678afecb367f032d93F642f64180aa3
uvicorn backend.app.main:app --reload --port 8000     # à lancer depuis la RACINE du dépôt
```

> Le backend s'importe sous le nom `backend.app...` : lancez toujours `uvicorn` depuis la racine du dépôt, pas depuis `backend/`.

**4. Frontend**

```bash
cd frontend
npm ci
export NEXT_PUBLIC_API_URL=http://localhost:8000
export NEXT_PUBLIC_CONTRACT_ADDRESS=0x5FbDB2315678afecb367f032d93F642f64180aa3
export NEXT_PUBLIC_CHAIN_ID=31337
npm run dev                                           # http://localhost:3000
```

---

## API REST

Préfixe `/api/v1`. Les erreurs ont toujours la forme `{"detail": "message"}`.

| Méthode | Route | Entrée | Réponse | Erreurs |
|---|---|---|---|---|
| GET | `/health` | — | `{"status": "ok"}` | — |
| POST | `/api/v1/hash` | `file` (PDF, multipart) | `{"sha256", "size"}` | 400 pas un PDF · 413 trop gros |
| POST | `/api/v1/verify` | `file` (PDF) + `diploma_id` (formulaire) | `status`, `diploma_id`, `computed_hash`, `onchain_hash`, `issuer`, `issued_at`, `revoked` | 400 · 413 · 503 blockchain inaccessible |
| GET | `/api/v1/diplomas/{diploma_id}` | identifiant | même structure, sans PDF | 404 inconnu · 503 |

```bash
curl -F "file=@diplome.pdf" http://localhost:8000/api/v1/hash
curl -F "diploma_id=DIP-2026-0001" -F "file=@diplome.pdf" http://localhost:8000/api/v1/verify
curl http://localhost:8000/api/v1/diplomas/DIP-2026-0001
```

Le type de fichier est contrôlé sur les octets magiques `%PDF-`, pas sur l'extension. Le PDF est traité en mémoire et jamais stocké. Détails : [`docs/api.md`](docs/api.md) et http://localhost:8000/docs.

---

## Configuration (variables d'environnement)

Modèle : [`.env.example`](.env.example). Ne committez jamais `.env`.

| Variable | Utilisée par | Défaut | Rôle |
|---|---|---|---|
| `CONTRACT_ADDRESS` | backend, deploy | — | Adresse de `DiplomaRegistry` (obligatoire pour le backend) |
| `NEXT_PUBLIC_CONTRACT_ADDRESS` | frontend (build) | — | Même adresse, côté navigateur |
| `NEXT_PUBLIC_CHAIN_ID` | frontend (build) | `31337` | `31337` (local) ou `11155111` (Sepolia) |
| `NEXT_PUBLIC_API_URL` | frontend (build) | `http://localhost:8000` | URL du backend vue du navigateur |
| `RPC_URL` | backend | `http://127.0.0.1:8545` | Nœud JSON-RPC |
| `MAX_UPLOAD_MB` | backend | `10` | Taille maximale d'un PDF |
| `LOCAL_RPC_URL` | contracts | `http://127.0.0.1:8545` | Nœud ciblé par `--network localhost` |
| `SEPOLIA_RPC_URL` | contracts | RPC public | Nœud Sepolia |
| `DEPLOYER_PRIVATE_KEY` | contracts | — | Clé d'un compte **de test** pour Sepolia |

---

## Tests, lint et CI

### Tout lancer en local

```bash
# Contrat (Hardhat)
cd contracts && npm ci && npx hardhat test

# Backend (FastAPI)
cd backend && pip install -r requirements-dev.txt
ruff check .
pytest -m "not integration"

# Frontend (Next.js)
cd frontend && npm ci
npm run lint && npm test && npm run build
```

`make test` enchaîne les trois suites (Linux/macOS) et `make lint` lance les deux linters.

### Tests d'intégration (nœud réel)

Ils interrogent un vrai nœud avec le contrat déployé :

```bash
docker compose up --build -d
docker compose --profile test run --rm --no-deps backend-test pytest -m integration
```

### Intégration continue

Le workflow [`.github/workflows/ci.yml`](.github/workflows/ci.yml) s'exécute à chaque push et pull request sur `main` :

| Job | Étapes |
|---|---|
| **Contrats (Hardhat)** | `npm ci` → `hardhat compile` → `hardhat test` |
| **Backend (FastAPI)** | `pip install -r requirements-dev.txt` → `ruff check .` → `pytest -m "not integration"` |
| **Frontend (Next.js)** | `npm ci` → `npm run lint` → `npm test` → `npm run build` |
| **Docker** | `docker compose config -q` → `docker compose build` (après réussite du backend et du frontend) |

---

## Réseau Quorum et agents de sécurité

La même plateforme tourne sur un réseau Quorum (Besu IBFT2, 4 validateurs, `chainId` 1337) :
[`docs/quorum-deployment.md`](docs/quorum-deployment.md). Les agents de sécurité ciblent ce réseau :
[`agents/README.md`](agents/README.md). Le notebook d'analyse regroupe toutes les données :
[`notebooks/security_analysis.ipynb`](notebooks/security_analysis.ipynb).

```bash
./infra/quorum/run-local-nodes.sh start           # ou docker compose -f infra/quorum/docker-compose.quorum.yml up -d
./infra/quorum/check_network.sh
cd contracts && QUORUM_RPC_URL=http://127.0.0.1:20000 QUORUM_DEPLOYER_PRIVATE_KEY=0x… npx hardhat run scripts/deploy.js --network quorum
```

## Déploiement sur Sepolia

Étape manuelle, avec **un compte de test sans fonds réels** :

1. Obtenez une URL RPC Sepolia auprès du fournisseur de votre choix, et de l'ETH de test via un faucet.
2. Dans `.env` : `SEPOLIA_RPC_URL=...` et `DEPLOYER_PRIVATE_KEY=...` (jamais committés).
3. `cd contracts && npx hardhat run scripts/deploy.js --network sepolia`
4. Reportez l'adresse affichée dans `CONTRACT_ADDRESS` et `NEXT_PUBLIC_CONTRACT_ADDRESS`, puis mettez `NEXT_PUBLIC_CHAIN_ID=11155111` et `RPC_URL` (backend) vers votre nœud Sepolia.
5. Reconstruisez le frontend (`docker compose up --build`) : les variables `NEXT_PUBLIC_*` sont figées au build.

Détails : [`docs/deployment.md`](docs/deployment.md).

Après toute modification du contrat, régénérez l'ABI du backend :

```bash
cd contracts && npx hardhat compile && node scripts/export-abi.cjs
```

---

## Dépannage

| Symptôme | Cause probable | Solution |
|---|---|---|
| `503 Blockchain inaccessible : CONTRACT_ADDRESS n'est pas défini` | Variable absente | Renseignez `CONTRACT_ADDRESS` dans `.env` ou l'environnement |
| `503 … appel getDiploma en échec` | Nœud arrêté, ou contrat non déployé à cette adresse | Relancez `docker compose down && up --build` ; vérifiez l'adresse |
| `deploy` affiche « ATTENTION : CONTRACT_ADDRESS … ne correspond pas » | Nœud non vierge ou ordre de déploiement différent | Copiez l'adresse affichée dans `.env` (2 variables) et relancez avec `--build` |
| « Mauvais réseau dans MetaMask » | Chaîne ≠ `NEXT_PUBLIC_CHAIN_ID` | Basculez MetaMask sur le réseau 31337 (ou 11155111) |
| `AccessControlUnauthorizedAccount` à l'émission | Le compte n'a pas `UNIVERSITY_ROLE` | Utilisez le compte déployeur, ou accordez le rôle avec `grantRole` |
| `NotIssuer` à la révocation | Compte ≠ émetteur d'origine | Signez avec le compte qui a émis le diplôme |
| `DiplomaAlreadyExists` | Identifiant déjà utilisé | Choisissez un autre identifiant |
| `ModuleNotFoundError: backend` | `uvicorn`/`pytest` lancé depuis le mauvais dossier | `uvicorn` depuis la racine ; `pytest` depuis `backend/` |
| Le frontend appelle toujours l'ancienne adresse | `NEXT_PUBLIC_*` figées au build | `docker compose up --build` |
| Hardhat : `Couldn't download compiler version list` | Pas d'accès réseau pour télécharger `solc` | Vérifiez votre connexion / proxy |

---

## Sécurité et limites

1. Le SHA-256 est calculé par le backend : il faut lui faire confiance. Une amélioration consisterait à le calculer dans le navigateur.
2. Seule l'empreinte va sur la blockchain, jamais le PDF. Les identifiants sont pseudonymisés et **ne doivent jamais contenir de donnée personnelle** (une blockchain publique est immuable).
3. Le backend n'a accès qu'en lecture ; la clé privée reste dans MetaMask, sur le poste de l'université.
4. Le contrat n'a pas fait l'objet d'un audit de sécurité.
5. La révocation est définitive (pas de réactivation).
6. Taille maximale d'un PDF : 10 Mo (`MAX_UPLOAD_MB`).
7. Réseaux de test uniquement (Hardhat local, Sepolia). Utilisez HTTPS (TLS) devant le backend dès qu'il sort d'une machine locale.
8. **Extension sécurité multi-agents (LangGraph + Quorum)** : trois agents (attaquant, défenseur, contrôleur de surveillance) sur un réseau Quorum local (Besu IBFT2). Points clés :
   - Tout tourne en local (pas de clé API payante). LLM optionnel (`AGENTS_USE_LLM=1`, Ollama).
   - Mode simulation par défaut ; `--execute` n'attaque que `127.0.0.1` / `localhost`.
   - Aucune exploitation cryptographique réelle : des requêtes RPC et des transactions mal formées.
   - Voir `agents/README.md` (lancement) et `infra/quorum/README.md` (réseau).

Détails : [`docs/security-agents.md`](docs/security-agents.md).

---

## Documentation détaillée

| Document | Contenu |
|---|---|
| [`docs/scope.md`](docs/scope.md) | Périmètre du projet |
| [`docs/contract.md`](docs/contract.md) | Smart contract, erreurs, événements |
| [`docs/api.md`](docs/api.md) | API REST |
| [`docs/hashing.md`](docs/hashing.md) | Calcul des empreintes |
| [`docs/frontend.md`](docs/frontend.md) | Pages et variables du frontend |
| [`docs/deployment.md`](docs/deployment.md) | Docker et Sepolia |
| [`docs/security.md`](docs/security.md) | Modèle de menace et limites |
| [`docs/results.md`](docs/results.md) | Mesures et résultats |
| [`docs/report.md`](docs/report.md) | Rapport |
| [`docs/implementation-plan.md`](docs/implementation-plan.md) | Plan d'implémentation |

Une démo pédagogique d'une chaîne de hachage (sans blockchain réelle) est fournie dans `scripts/hashchain_demo.py` :

```bash
python scripts/hashchain_demo.py
```
#   C o m m e n t a i r e   t e s t  
 