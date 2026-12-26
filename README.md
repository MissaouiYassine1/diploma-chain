# DiplomaChain

[![CI](https://github.com/MissaouiYassine1/diploma-chain/actions/workflows/ci.yml/badge.svg)](https://github.com/MissaouiYassine1/diploma-chain/actions/workflows/ci.yml)

Vérification d'authenticité de diplômes par blockchain (projet pédagogique).

> **À usage pédagogique uniquement.** Ne pas utiliser avec de vraies données de diplômes ni sur le réseau principal Ethereum. Les clés Hardhat/Quorum/Sepolia de ce dépôt sont publiques.

Une université enregistre l'**empreinte SHA-256** d'un diplôme dans un smart contract Ethereum. Un employeur dépose ensuite le PDF et obtient immédiatement son statut : **authentique**, **falsifié**, **révoqué** ou **inconnu**, sans avoir à contacter l'université.

Seule l'empreinte est publiée. Le PDF et les données personnelles ne quittent jamais l'environnement de l'université.

> ⚠️ Projet pédagogique. Ne l'utilisez ni avec de vraies données de diplômes, ni sur le réseau principal d'Ethereum.

### Par où commencer ?

| Je veux… | Aller à |
|---|---|
| Comprendre l'idée et l'architecture | [Comprendre le projet](#comprendre-le-projet) |
| Essayer l'application en quelques minutes | [Démarrage rapide](#démarrage-rapide-docker), puis [MetaMask](#configurer-metamask) et le [scénario guidé](#scénario-guidé-émettre-vérifier-falsifier-révoquer) |
| Développer ou lancer les tests | [Lancer sans Docker](#lancer-sans-docker) et [Tests, lint et CI](#tests-lint-et-ci) |
| Utiliser le réseau Quorum ou les agents de sécurité | [Réseau Quorum](#réseau-quorum) et [Agents de sécurité](#agents-de-sécurité-langgraph) |
| Déployer sur un réseau de test public | [Déploiement sur Sepolia](#déploiement-sur-sepolia) |
| Résoudre une erreur | [Dépannage](#dépannage) |

---

## Sommaire

1. [Comprendre le projet](#comprendre-le-projet)
2. [Structure du dépôt](#structure-du-dépôt)
3. [Démarrage rapide (Docker)](#démarrage-rapide-docker)
4. [Configurer MetaMask](#configurer-metamask)
5. [Utiliser l'application](#utiliser-lapplication)
6. [Scénario guidé](#scénario-guidé-émettre-vérifier-falsifier-révoquer)
7. [Lancer sans Docker](#lancer-sans-docker)
8. [API REST](#api-rest)
9. [Configuration (variables d'environnement)](#configuration-variables-denvironnement)
10. [Tests, lint et CI](#tests-lint-et-ci)
11. [Réseau Quorum](#réseau-quorum)
12. [Agents de sécurité (LangGraph)](#agents-de-sécurité-langgraph)
13. [Déploiement sur Sepolia](#déploiement-sur-sepolia)
14. [Dépannage](#dépannage)
15. [Sécurité et limites](#sécurité-et-limites)
16. [Documentation détaillée](#documentation-détaillée)

---

## Comprendre le projet

### L'idée en quatre étapes

1. **Empreinte.** Le SHA-256 d'un fichier est une « empreinte digitale » de 64 caractères hexadécimaux. Modifier un seul octet du PDF change complètement l'empreinte, et l'on ne peut pas retrouver le PDF à partir d'elle.
2. **Enregistrement.** L'université enregistre le couple *(identifiant pseudonymisé, empreinte)* dans le smart contract, par une transaction qu'elle signe dans MetaMask.
3. **Vérification.** L'employeur dépose le PDF et l'identifiant. Le backend recalcule l'empreinte, lit le registre et compare.
4. **Garantie.** La blockchain assure que l'enregistrement n'a pas pu être modifié après coup et qu'il provient d'un compte autorisé. Aucune donnée personnelle n'y figure.

### Architecture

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
| **Contrat** | `contracts/` | `DiplomaRegistry` (Solidity 0.8.28, Hardhat 3, OpenZeppelin `AccessControl`). Stocke empreinte, émetteur, date et statut de révocation. Compilé pour l'EVM **London** afin de rester compatible avec Quorum. |
| **Backend** | `backend/` | API FastAPI : calcule le SHA-256 d'un PDF, lit la blockchain (web3.py) et applique les règles de statut. Ne détient **aucune clé privée**. |
| **Frontend** | `frontend/` | Next.js 16 / React 19 / Tailwind 4. Pages d'émission, de vérification et de révocation. Les transactions sont signées dans **MetaMask** (ethers v6). |
| **Réseau Quorum** | `infra/quorum/` | Réseau Besu IBFT2 à 4 validateurs, alternative locale à Hardhat. |
| **Agents** | `agents/` | Trois agents LangGraph (attaquant, défenseur, contrôleur) qui testent la résilience du réseau Quorum. |

Qui fait quoi : l'**émission** et la **révocation** passent par le navigateur et MetaMask (le backend n'y participe que pour calculer l'empreinte à l'émission). La **vérification** passe uniquement par le backend, en lecture seule : elle ne demande ni MetaMask ni compte.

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
- **Révoquer** (`revokeDiploma`) : réservé au compte qui a émis le diplôme. La révocation est définitive.
- **Lire** (`getDiploma`) : public, ne revert jamais pour un diplôme inconnu.
- Le déployeur reçoit `DEFAULT_ADMIN_ROLE` et peut accorder `UNIVERSITY_ROLE` à d'autres comptes. Le script de déploiement lui accorde aussi `UNIVERSITY_ROLE` : le déployeur sert d'« université de démonstration ».

### Petit lexique

| Terme | Signification dans ce projet |
|---|---|
| **Empreinte / hash** | SHA-256 du PDF, 64 caractères hexadécimaux. |
| **Smart contract** | Programme déployé sur la blockchain : ici le registre `DiplomaRegistry`. |
| **Nœud** | Programme qui détient une copie de la blockchain et répond aux requêtes JSON-RPC. |
| **Hardhat** | Outil de développement ; son nœud local est éphémère et se réinitialise à chaque arrêt. |
| **MetaMask** | Extension de navigateur qui détient la clé privée et signe les transactions. |
| **Sepolia** | Réseau de test public d'Ethereum (ETH sans valeur). |
| **Quorum / Besu IBFT2** | Réseau local de 4 validateurs, utilisé pour les agents de sécurité. |
| **Gas** | Frais d'une transaction ; sans valeur réelle sur les réseaux locaux et de test. |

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
│   └── scripts/           # generate_samples.py, bench.py, quorum_e2e.py
├── frontend/              # Interface Next.js
│   ├── app/               # pages : /, /issue, /verify, /revoke
│   ├── components/        # Notice, classes partagées
│   ├── lib/               # api.ts (backend), contract.ts (MetaMask), status.ts
│   └── tests/             # Vitest
├── agents/                # agents de sécurité LangGraph
│   ├── attacker/ defender/ monitor/ graph/   # les trois agents et le graphe
│   ├── benchmark/         # comparatif agents LLM vs règles
│   ├── orchestrator.py    # point d'entrée : python -m agents.orchestrator
│   ├── reporting/         # génération des notebooks d'analyse
│   └── tests/             # tests unitaires (sans réseau ni LLM)
├── infra/quorum/          # réseau Quorum (Besu IBFT2) : compose, genesis, scripts
├── notebooks/             # security_analysis.ipynb + données versionnées notebooks/data/
├── scripts/
│   ├── hashchain_demo.py  # démo pédagogique : chaîne de hachage en 30 lignes
│   ├── ci-local.sh        # reproduit la CI backend + agents en local
│   └── check_text_files.py  # vérifie l'encodage UTF-8 des fichiers de configuration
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
- Les ports **3000**, **8000** et **8545** doivent être libres.

### Lancement

Depuis la racine du projet :

```bash
# 1. Créer le fichier de configuration (une seule fois)
cp .env.example .env            # PowerShell : Copy-Item .env.example .env

# 2. Lancer toute la stack
docker compose down
docker compose up --build
```

Le premier lancement prend plusieurs minutes (téléchargement des images, installation des dépendances). Les services démarrent dans cet ordre : `chain` (nœud Hardhat) → `deploy` (déploiement du contrat, puis arrêt) → `backend` → `frontend`.

Quand `deploy` termine, il affiche :

```
DiplomaRegistry deployed to: 0x…
UNIVERSITY_ROLE granted to: 0xf39F…
```

### Contrôler l'adresse du contrat (à faire au premier lancement)

L'adresse affichée doit être **identique** à `CONTRACT_ADDRESS` dans `.env`. Sur un nœud vierge, le premier contrat déployé par le compte Hardhat n°0 a normalement l'adresse `0x5FbDB2315678afecb367f032d93F642f64180aa3`.

Si les deux adresses diffèrent, `deploy` affiche `ATTENTION : CONTRACT_ADDRESS … ne correspond pas` et s'arrête en erreur ; **le backend ne démarre alors pas** (Compose attend la fin réussie de `deploy`). Pour corriger :

1. Relevez l'adresse affichée (`docker compose logs deploy`).
2. Copiez-la dans `.env`, dans `CONTRACT_ADDRESS` (seule variable lue par Docker Compose) et, par cohérence, dans `NEXT_PUBLIC_CONTRACT_ADDRESS`.
3. Relancez : `docker compose down && docker compose up --build`.

Les variables `NEXT_PUBLIC_*` sont figées dans le JavaScript au moment du build : sans `--build`, le frontend garde l'ancienne adresse.

### Vérifier que tout fonctionne

```bash
docker compose ps                                       # chain, backend, frontend « running » ; deploy « exited (0) »
curl http://localhost:8000/health                       # {"status":"ok"}
curl http://localhost:8000/api/v1/diplomas/DIP-TEST     # 404 « Diplôme inconnu » : le backend lit bien la blockchain
```

(PowerShell : utilisez `curl.exe` à la place de `curl`.) Une réponse **503** à la dernière commande signale un problème de connexion au nœud ou d'adresse de contrat : voir [Dépannage](#dépannage).

### Services

| Service | URL | Description |
|---|---|---|
| Frontend | http://localhost:3000 | Interface (émettre, vérifier, révoquer) |
| Backend | http://localhost:8000 | API REST |
| Swagger | http://localhost:8000/docs | Documentation interactive de l'API |
| Nœud Hardhat | http://localhost:8545 | JSON-RPC du réseau local |

Pour arrêter : `docker compose down` (ou `make down`). Pour tout supprimer (conteneurs et volumes) : `make clean`.

> **Important.** Relancez toujours `docker compose down` avant `up`. Le nœud Hardhat est éphémère : sans cela, le contrat n'est pas redéployé sur une chaîne vide et l'adresse ne correspond plus. Chaque redémarrage efface aussi tous les diplômes enregistrés.

---

## Configurer MetaMask

1. **Ajouter le réseau local** : URL RPC `http://127.0.0.1:8545`, identifiant de chaîne `31337`, symbole `ETH`.
2. **Importer le compte université** : le premier compte du nœud Hardhat est le déployeur, il a le rôle d'université. C'est le compte n°0 de Hardhat, dont la clé privée est publique :
   ```
   0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80
   ```
   > Cette clé est **publique** et ne vaut que sur un réseau local. Ne l'utilisez jamais sur un vrai réseau.
3. Sélectionnez ce réseau et ce compte dans MetaMask avant d'émettre ou de révoquer.

La vérification (`/verify`) n'a **pas** besoin de MetaMask.

> **Après chaque redémarrage du nœud Hardhat**, MetaMask garde en mémoire l'ancien état de la chaîne (compteur de transactions) et peut bloquer ou refuser vos transactions. Corrigez-le dans MetaMask : *Paramètres → Avancé → Effacer les données de l'onglet d'activité* (*Clear activity tab data*).

---

## Utiliser l'application

1. **Émettre** (`/issue`) : saisissez un identifiant pseudonymisé (ex. `DIP-2026-0001`) et choisissez le PDF. Le backend calcule l'empreinte, puis MetaMask vous demande de signer la transaction `issueDiploma`. L'empreinte et le hash de la transaction s'affichent.
2. **Vérifier** (`/verify`) : saisissez l'identifiant et déposez le PDF. Le statut s'affiche en couleur, avec l'empreinte calculée, l'empreinte enregistrée, l'émetteur, la date d'émission et l'état de révocation.
3. **Révoquer** (`/revoke`) : saisissez l'identifiant ; seul le compte émetteur peut signer. Une nouvelle vérification renvoie alors `revoque`.

### Scénario guidé : émettre, vérifier, falsifier, révoquer

Ce parcours couvre les trois démonstrations du projet (D1, D2, D3 de [`docs/scope.md`](docs/scope.md)). Il suppose la stack démarrée et MetaMask configuré.

**0. Générer des PDF de test** (une fois, Python suffit, aucune dépendance) :

```bash
cd backend && python scripts/generate_samples.py   # écrit dans backend/samples/
```

Cela crée 10 diplômes fictifs `DIP-2026-0001.pdf` à `DIP-2026-0010.pdf`, 10 falsifications `FALS-01.pdf` à `FALS-10.pdf` et un `manifest.json`. Chaque `FALS-NN.pdf` est le diplôme `DIP-2026-000N` dont un élément a été modifié.

| Étape | Page | Saisie | Résultat attendu |
|---|---|---|---|
| 1. Émettre | `/issue` | Identifiant `DIP-2026-0001`, fichier `DIP-2026-0001.pdf`, signature dans MetaMask | « Diplôme émis » avec le hash de transaction |
| 2. Vérifier l'original | `/verify` | `DIP-2026-0001` + `DIP-2026-0001.pdf` | **Authentique** (vert) ; les deux empreintes sont identiques |
| 3. Vérifier une falsification | `/verify` | `DIP-2026-0001` + `FALS-01.pdf` | **Falsifié** (rouge) ; les deux empreintes diffèrent |
| 4. Vérifier un inconnu | `/verify` | `DIP-2026-0099` + n'importe quel PDF | **Inconnu** (gris) |
| 5. Révoquer | `/revoke` | `DIP-2026-0001`, même compte MetaMask | « Diplôme révoqué » |
| 6. Revérifier l'original | `/verify` | `DIP-2026-0001` + `DIP-2026-0001.pdf` | **Révoqué** (violet), même si le PDF est intact |

Pour mesurer la détection sur l'ensemble du jeu, émettez les 10 diplômes authentiques puis lancez `cd backend && python scripts/bench.py` (nécessite `pip install httpx`). La procédure complète est dans [`docs/results.md`](docs/results.md).

---

## Lancer sans Docker

Prérequis : **Node.js 22**, **Python 3.12**, MetaMask. Au premier lancement, Hardhat télécharge le compilateur Solidity : une connexion Internet est nécessaire.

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
# notez l'adresse affichée ("DiplomaRegistry deployed to: 0x...")
```

Sur un nœud neuf, c'est normalement `0x5FbDB2315678afecb367f032d93F642f64180aa3`. Si vous redéployez sur un nœud déjà utilisé, l'adresse change : utilisez toujours celle qui est affichée.

**3. Backend**

```bash
python -m venv .venv && source .venv/bin/activate     # Windows : .venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt

export RPC_URL=http://127.0.0.1:8545                  # PowerShell : $env:RPC_URL="..."
export CONTRACT_ADDRESS=<adresse affichée à l'étape 2>
uvicorn backend.app.main:app --reload --port 8000     # à lancer depuis la RACINE du dépôt
```

> Le backend s'importe sous le nom `backend.app...` : lancez toujours `uvicorn` depuis la racine du dépôt, pas depuis `backend/`.
>
> Ni `uvicorn`, ni Hardhat, ni Next.js ne lisent le fichier `.env` : hors Docker, les variables se définissent avec `export` (ou `$env:` sous PowerShell).

**4. Frontend**

```bash
cd frontend
npm ci
export NEXT_PUBLIC_API_URL=http://localhost:8000
export NEXT_PUBLIC_CONTRACT_ADDRESS=<adresse affichée à l'étape 2>
export NEXT_PUBLIC_CHAIN_ID=31337
npm run dev                                           # http://localhost:3000
```

### Après une modification du contrat

Régénérez l'ABI utilisée par le backend :

```bash
cd contracts && npx hardhat compile && node scripts/export-abi.cjs
```

---

## API REST

Préfixe `/api/v1`. Les erreurs ont toujours la forme `{"detail": "message"}`. Valeurs de `status` : `authentique`, `falsifie`, `revoque`, `inconnu`.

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

À noter :

- `/verify` sur un diplôme absent répond **200** avec `status: "inconnu"` ; seule la route `GET /diplomas/{id}` répond 404.
- L'identifiant `diploma_id` ne doit pas être vide et fait au plus 100 caractères (sinon 400).
- Le type de fichier est contrôlé sur les octets magiques `%PDF-`, pas sur l'extension. Le PDF est traité en mémoire et jamais stocké.

Détails : [`docs/api.md`](docs/api.md) et http://localhost:8000/docs.

---

## Configuration (variables d'environnement)

Modèle : [`.env.example`](.env.example). Ne committez jamais `.env`.

**Qui lit `.env` ?** Uniquement Docker Compose. Il n'en retient que `CONTRACT_ADDRESS` et `NEXT_PUBLIC_CHAIN_ID` (voir `docker-compose.yml`) ; les autres valeurs Docker (`RPC_URL`, `MAX_UPLOAD_MB`, `NEXT_PUBLIC_API_URL`) sont écrites en dur dans ce fichier. Hors Docker, définissez les variables dans le shell.

| Variable | Utilisée par | Défaut | Rôle |
|---|---|---|---|
| `CONTRACT_ADDRESS` | Docker Compose (deploy, backend, build du frontend), backend, agents | voir ci-dessous | Adresse de `DiplomaRegistry` |
| `NEXT_PUBLIC_CONTRACT_ADDRESS` | frontend lancé hors Docker | — | Même adresse, côté navigateur (Docker utilise `CONTRACT_ADDRESS`) |
| `NEXT_PUBLIC_CHAIN_ID` | frontend (build) | `31337` | `31337` Hardhat · `11155111` Sepolia · `1337` Quorum |
| `NEXT_PUBLIC_API_URL` | frontend (build) | `http://localhost:8000` | URL du backend vue du navigateur (fixée dans `docker-compose.yml`) |
| `NETWORK` | backend | `hardhat` | `hardhat` ou `quorum` ; ne change que les valeurs par défaut de `RPC_URL` et `CONTRACT_ADDRESS` |
| `RPC_URL` | backend | `http://127.0.0.1:8545` (`hardhat`), `http://127.0.0.1:20000` (`quorum`) | Nœud JSON-RPC (Docker : `http://chain:8545`) |
| `MAX_UPLOAD_MB` | backend | `10` | Taille maximale d'un PDF (Docker : modifier `docker-compose.yml`) |
| `CORS_ORIGINS` | backend | `http://localhost:3000,http://127.0.0.1:3000` | Origines autorisées à appeler l'API depuis le navigateur (séparées par des virgules) |
| `LOCAL_RPC_URL` | contracts | `http://127.0.0.1:8545` | Nœud ciblé par `--network localhost` |
| `SEPOLIA_RPC_URL` | contracts | RPC public | Nœud Sepolia |
| `DEPLOYER_PRIVATE_KEY` | contracts | — | Clé d'un compte **de test** pour Sepolia |
| `QUORUM_RPC_URL` | contracts, `quorum_e2e.py` | `http://127.0.0.1:20000` | Nœud Quorum |
| `QUORUM_DEPLOYER_PRIVATE_KEY` | contracts, `quorum_e2e.py` | — | Clé de dev du compte financé du genesis |
| `AGENTS_NODE_URLS` | agents | les 4 nœuds locaux (ports 20000, 20002, 20004, 20006) | URLs RPC des nœuds ciblés, séparées par des virgules |
| `AGENTS_DATA_DIR` | agents | `agents/data` | Dossier de sortie des événements et des runs |
| `AGENTS_USE_LLM` | agents | `0` | `1` pour le routage par LLM local (Ollama) |

**Adresse par défaut du contrat.** Avec `NETWORK=hardhat`, le backend utilise `0x5FbDB2315678afecb367f032d93F642f64180aa3` si `CONTRACT_ADDRESS` est absent ; avec `NETWORK=quorum`, la valeur par défaut est vide et le backend répond 503 tant qu'elle n'est pas définie. Définissez toujours `CONTRACT_ADDRESS` explicitement.

---

## Tests, lint et CI

### Tout lancer en local

```bash
# Contrat (Hardhat) : télécharge le compilateur Solidity au premier lancement
cd contracts && npm ci && npx hardhat test

# Backend (FastAPI)
cd backend && pip install -r requirements-dev.txt
ruff check .
pytest -m "not integration"

# Frontend (Next.js)
cd frontend && npm ci
npm run lint && npm test && npm run build

# Agents (LLM et réseau mockés)
cd agents && pip install -r requirements.txt
pytest tests
```

Le backend et les agents se testent depuis leur propre dossier (leur `pytest.ini` ajoute la racine du dépôt au chemin Python).

### Raccourcis `make` (Linux/macOS)

| Commande | Effet |
|---|---|
| `make up` / `make down` | `docker compose down` puis `up --build` / arrêt |
| `make logs` / `make ps` | Journaux / état des services |
| `make test` | Contrat + backend + frontend en local (dépendances à installer avant) |
| `make lint` | `ruff` (backend) + ESLint (frontend) |
| `make test-backend` | Tests unitaires du backend dans une image Docker, sans dépendance locale |
| `make integration` | Tests d'intégration contre la stack démarrée par `make up` |
| `make clean` | Arrête la stack et supprime les volumes |

Les tests des agents ne sont pas dans `make test` : lancez `pytest tests` depuis `agents/`.

### Tests d'intégration (nœud réel)

Ils interrogent un vrai nœud avec le contrat déployé (ils sont ignorés si `CONTRACT_ADDRESS` n'est pas défini) :

```bash
docker compose up --build -d
docker compose --profile test run --rm --no-deps backend-test pytest -m integration
```

### Reproduire la CI avant un push

```bash
bash scripts/ci-local.sh          # backend + agents, dans des environnements Python neufs et un shell vide
python scripts/check_text_files.py  # contrôle l'encodage UTF-8 des fichiers de configuration
```

`check_text_files.py` détecte les fichiers enregistrés en UTF-16 (typiquement après un `echo … >> fichier` dans PowerShell), qui font échouer `pip` avec `Invalid requirement`.

### Intégration continue

Le workflow [`.github/workflows/ci.yml`](.github/workflows/ci.yml) s'exécute à chaque push et pull request sur `main` :

| Job | Étapes |
|---|---|
| **Contrats (Hardhat)** | `npm ci` → `hardhat compile` → `hardhat test` |
| **Backend (FastAPI)** | `check_text_files.py` → `pip install -r requirements-dev.txt` → `ruff check .` → `pytest -m "not integration"` |
| **Frontend (Next.js)** | `npm ci` → `npm run lint` → `npm test` → `npm run build` |
| **Agents** | `check_text_files.py` → `pip install -r requirements.txt` → `pytest tests` |
| **Docker** | `docker compose config -q` → `docker compose build` (après réussite du backend, du frontend et des agents) |

---

## Réseau Quorum

La même plateforme tourne sur un réseau Quorum (Besu IBFT2, 4 validateurs, `chainId` 1337) : même contrat, même backend, mêmes règles de statut. Seul le réseau change. Détails : [`docs/quorum-deployment.md`](docs/quorum-deployment.md) et [`infra/quorum/README.md`](infra/quorum/README.md).

> Le `docker-compose.yml` de la racine est câblé sur le nœud Hardhat. Pour Quorum, lancez le backend et le frontend **sans Docker** (voir [Lancer sans Docker](#lancer-sans-docker)).

**1. Démarrer le réseau**

```bash
cd infra/quorum
docker compose -f docker-compose.quorum.yml up -d
./check_network.sh                 # après ~15 s : 4 nœuds « OK », blocs en progression
```

Sans Docker (binaire Besu 24.3.0 et Java 17+) : `export BESU_BIN=…` puis `./infra/quorum/run-local-nodes.sh start` depuis la racine (`stop` pour arrêter).

**2. Déployer le contrat** (compte de dev financé dans le genesis, clé publique et sans valeur réelle)

```bash
cd contracts
npm ci
QUORUM_RPC_URL=http://127.0.0.1:20000 \
QUORUM_DEPLOYER_PRIVATE_KEY=0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80 \
npx hardhat run scripts/deploy.js --network quorum
```

**3. Utiliser l'application sur Quorum**

```bash
# Backend (depuis la racine)
export NETWORK=quorum RPC_URL=http://127.0.0.1:20000 CONTRACT_ADDRESS=<adresse déployée>
uvicorn backend.app.main:app --port 8000

# Frontend
export NEXT_PUBLIC_CHAIN_ID=1337 NEXT_PUBLIC_CONTRACT_ADDRESS=<adresse déployée>
cd frontend && npm run dev
```

Dans MetaMask : ajoutez un réseau RPC `http://127.0.0.1:20000`, chaîne `1337`, symbole `ETH`, puis importez la même clé de dev que ci-dessus.

**4. Scénario complet automatisé** (émet 5 diplômes dont 1 révoqué, puis vérifie 7 cas)

```bash
pip install -r backend/requirements.txt
export QUORUM_RPC_URL=http://127.0.0.1:20000 CONTRACT_ADDRESS=<adresse déployée> \
       QUORUM_DEPLOYER_PRIVATE_KEY=0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80
python backend/scripts/quorum_e2e.py --out agents/data/quorum_e2e.json
```

Le script échoue si le contrat contient déjà `DIP-2026-0001` : déployez un contrat neuf. Pour tout réinitialiser : `docker compose -f docker-compose.quorum.yml down -v`.

---

## Agents de sécurité (LangGraph)

Trois agents coopèrent pour tester la résilience du réseau Quorum :

| Agent | Rôle |
|---|---|
| **Attaquant** | Joue 4 scénarios : inondation RPC, spam de transactions invalides, émission non autorisée, isolement d'un pair. |
| **Défenseur** | Limite le débit, redémarre un nœud en panne, constate le contrôle d'accès. |
| **Contrôleur** | Surveille les nœuds à chaque passage, lève des alertes et décide qui agit ensuite. |

Tout tourne en local, sans clé API payante. **Par défaut, c'est une simulation** : le mode `--execute` n'est accepté que pour des cibles `127.0.0.1` / `localhost`, et aucune exploitation cryptographique réelle n'est effectuée (uniquement des requêtes RPC et des transactions mal formées).

```bash
pip install -r agents/requirements.txt                # depuis la racine, dans un venv Python 3.12

# 1. Simulation (par défaut) : aucune requête réelle, le réseau Quorum n'est pas nécessaire
python -m agents.orchestrator --max-iterations 6

# 2. Actions réelles (réseau Quorum démarré, voir ci-dessus)
export CONTRACT_ADDRESS=<adresse déployée sur Quorum>   # pour le scénario d'émission non autorisée
python -m agents.orchestrator --max-iterations 12 --execute

# 3. Surveillance seule
python -m agents.monitor.monitor_agent --interval 5 --cycles 20
```

Chaque run affiche un résumé JSON et est archivé dans `agents/data/runs/<run_id>/` (`events.jsonl`, `summary.json`). Ce dossier est ignoré par Git. Le routage par LLM est optionnel (`AGENTS_USE_LLM=1`, Ollama local) ; sans lui, le routage est déterministe.

Pour régénérer le notebook d'analyse hors ligne à partir des données versionnées (`notebooks/data/`) :

```bash
pip install -r agents/requirements-notebook.txt
python -m agents.reporting.build_notebook --execute   # écrit notebooks/security_analysis.ipynb
```

Le notebook historique des runs Quorum (`notebooks/quorum_security_analysis.ipynb`) se régénère avec `python -m agents.reporting.build_quorum_notebook --execute` lorsqu'un dossier `agents/data/runs/` existe.

Pour interpréter les résultats (par exemple, pourquoi un échec de `unauthorized_issue` est un *bon* résultat) : [`agents/README.md`](agents/README.md) et [`docs/security-agents.md`](docs/security-agents.md).

---

## Déploiement sur Sepolia

Étape manuelle, avec **un compte de test sans fonds réels**.

1. Obtenez une URL RPC Sepolia auprès du fournisseur de votre choix, et de l'ETH de test via un faucet.
2. Définissez les variables **dans votre shell** (Hardhat ne lit pas `.env`, ne les committez jamais) :
   ```bash
   export SEPOLIA_RPC_URL=...            # PowerShell : $env:SEPOLIA_RPC_URL="..."
   export DEPLOYER_PRIVATE_KEY=0x...
   ```
3. Déployez : `cd contracts && npm ci && npx hardhat run scripts/deploy.js --network sepolia`. Notez l'adresse affichée.
4. Lancez le backend et le frontend **sans Docker** (voir [Lancer sans Docker](#lancer-sans-docker)), avec :
   - backend : `RPC_URL` vers votre nœud Sepolia et `CONTRACT_ADDRESS=<adresse>` ;
   - frontend : `NEXT_PUBLIC_CONTRACT_ADDRESS=<adresse>` et `NEXT_PUBLIC_CHAIN_ID=11155111`.
5. Dans MetaMask, passez sur Sepolia avec le compte déployeur (il possède `UNIVERSITY_ROLE`).

> Pourquoi pas la stack Docker ? Son `docker-compose.yml` cible le nœud local (`RPC_URL=http://chain:8545`) et son service `deploy` s'arrête en erreur si l'adresse du contrat ne correspond pas au déploiement local.

Détails : [`docs/deployment.md`](docs/deployment.md).

---

## Dépannage

| Symptôme | Cause probable | Solution |
|---|---|---|
| `deploy` affiche « ATTENTION : CONTRACT_ADDRESS … ne correspond pas », puis le backend ne démarre pas (« dependency failed to start ») | L'adresse de `.env` n'est pas celle du déploiement | Copiez l'adresse affichée dans `.env` (voir [Contrôler l'adresse](#contrôler-ladresse-du-contrat-à-faire-au-premier-lancement)) et relancez `docker compose down && docker compose up --build` |
| `503 Blockchain inaccessible : CONTRACT_ADDRESS n'est pas défini` | Variable absente avec `NETWORK=quorum` | Définissez `CONTRACT_ADDRESS` dans l'environnement du backend |
| `503 … appel getDiploma en échec` | Nœud arrêté, `RPC_URL` incorrecte, ou aucun contrat à cette adresse | Relancez `docker compose down && up --build` ; vérifiez `RPC_URL` et l'adresse |
| `400 Fichier non valide : ce n'est pas un PDF` | Le fichier ne commence pas par `%PDF-` | Fournissez un vrai PDF |
| `413 Fichier trop volumineux` | PDF supérieur à `MAX_UPLOAD_MB` (10 Mo) | Réduisez le fichier, ou changez la limite (voir [Configuration](#configuration-variables-denvironnement)) |
| « Mauvais réseau dans MetaMask » | Chaîne ≠ `NEXT_PUBLIC_CHAIN_ID` | Basculez MetaMask sur le réseau 31337 (ou 11155111, ou 1337) |
| Transaction bloquée ou refusée après un redémarrage du nœud | MetaMask conserve l'ancien état de la chaîne | *Paramètres → Avancé → Effacer les données de l'onglet d'activité* |
| `AccessControlUnauthorizedAccount` à l'émission | Le compte n'a pas `UNIVERSITY_ROLE` | Utilisez le compte déployeur, ou accordez le rôle avec `grantRole` |
| `NotIssuer` à la révocation | Compte ≠ émetteur d'origine | Signez avec le compte qui a émis le diplôme |
| `DiplomaAlreadyExists` | Identifiant déjà utilisé | Choisissez un autre identifiant |
| `DiplomaNotFound` à la révocation | Identifiant jamais émis (ou nœud redémarré) | Vérifiez l'identifiant avec `GET /api/v1/diplomas/<id>` |
| Le frontend appelle toujours l'ancienne adresse | `NEXT_PUBLIC_*` figées au build | `docker compose up --build` |
| `port is already allocated` | Port 3000, 8000 ou 8545 déjà utilisé | Arrêtez le programme concerné, ou changez le port publié dans `docker-compose.yml` |
| `ModuleNotFoundError: backend` | `uvicorn` lancé depuis le mauvais dossier | `uvicorn` depuis la racine ; `pytest` depuis `backend/` |
| `pip` : `Invalid requirement` avec des `\x00` | Fichier enregistré en UTF-16 | `python scripts/check_text_files.py`, puis réenregistrez en UTF-8 |
| Hardhat : `HHE905 Couldn't download compiler version list` | Pas d'accès réseau pour télécharger `solc` | Vérifiez votre connexion / proxy |
| `curl` ne se comporte pas comme prévu sous PowerShell | `curl` est un alias de `Invoke-WebRequest` | Utilisez `curl.exe` |

---

## Sécurité et limites

1. Le SHA-256 est calculé par le backend : il faut lui faire confiance. Une amélioration consisterait à le calculer dans le navigateur.
2. Seule l'empreinte va sur la blockchain, jamais le PDF. Les identifiants sont pseudonymisés et **ne doivent jamais contenir de donnée personnelle** (une blockchain publique est immuable).
3. Le backend n'a accès qu'en lecture ; la clé privée reste dans MetaMask, sur le poste de l'université. Il ne propose en revanche ni authentification ni limitation de débit.
4. Le contrat n'a pas fait l'objet d'un audit de sécurité.
5. La révocation est définitive (pas de réactivation).
6. Taille maximale d'un PDF : 10 Mo (`MAX_UPLOAD_MB`).
7. Réseaux de test uniquement (Hardhat local, Quorum local, Sepolia). Les clés Hardhat et Quorum de ce dépôt sont **publiques**. Utilisez HTTPS (TLS) devant le backend dès qu'il sort d'une machine locale.
8. **Agents de sécurité** : simulation par défaut ; `--execute` n'attaque que `127.0.0.1` / `localhost` ; aucune exploitation cryptographique réelle (voir [Agents de sécurité](#agents-de-sécurité-langgraph)).

Détails : [`docs/security.md`](docs/security.md) et [`docs/security-agents.md`](docs/security-agents.md).

---

## Documentation détaillée

| Document | Contenu |
|---|---|
| [`docs/scope.md`](docs/scope.md) | Périmètre du projet, fonctionnalités F1 à F5, scénarios de démonstration |
| [`docs/contract.md`](docs/contract.md) | Smart contract, erreurs, événements |
| [`docs/api.md`](docs/api.md) | API REST |
| [`docs/hashing.md`](docs/hashing.md) | Calcul des empreintes |
| [`docs/frontend.md`](docs/frontend.md) | Pages et variables du frontend |
| [`docs/deployment.md`](docs/deployment.md) | Docker et Sepolia |
| [`docs/quorum-deployment.md`](docs/quorum-deployment.md) | Déploiement sur Quorum |
| [`docs/security.md`](docs/security.md) | Modèle de menace et limites |
| [`docs/security-agents.md`](docs/security-agents.md) | Scénarios des agents et résultats mesurés |
| [`docs/results.md`](docs/results.md) | Mesures et résultats (à compléter) |
| [`docs/report.md`](docs/report.md) | Rapport |
| [`docs/implementation-plan.md`](docs/implementation-plan.md) | Plan d'implémentation |
| [`docs/llm-comparison.md`](docs/llm-comparison.md) | Comparaison agents LLM vs règles |
| [`docs/notebook.md`](docs/notebook.md) | Inventaire des données et du notebook |
| [`docs/related-work.md`](docs/related-work.md) | Travaux connexes et références vérifiées |
| [`agents/README.md`](agents/README.md) | Agents : lancement, sémantique de `success`, limites |
| [`infra/quorum/README.md`](infra/quorum/README.md) | Réseau Quorum : fichiers, ports, régénération |
| [`contracts/README.md`](contracts/README.md), [`frontend/README.md`](frontend/README.md) | Commandes propres à chaque dossier |
| [`notebooks/security_analysis.ipynb`](notebooks/security_analysis.ipynb) | Analyse reproductible à partir des données versionnées |
| [`notebooks/quorum_security_analysis.ipynb`](notebooks/quorum_security_analysis.ipynb) | Données et analyse des runs Quorum |

Une démo pédagogique d'une chaîne de hachage (sans blockchain réelle) est fournie dans `scripts/hashchain_demo.py` :

```bash
python scripts/hashchain_demo.py
# Avant modification : ['Chaîne valide']
# Après modification : ['bloc 0 : contenu modifié', 'bloc 1 : lien avec le bloc précédent rompu']
```
