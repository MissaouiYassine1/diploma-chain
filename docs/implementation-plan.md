# DiplomaChain : plan d'implémentation

Ce document décrit l'ensemble du projet DiplomaChain, découpé en incréments et en sous-étapes. Chaque sous-étape indique les fichiers concernés, l'ordre des commandes `git add` et `git commit`, et les tests à réussir avant de committer.

Il précise `docs/scope.md`. Il ajoute les incréments Docker et CI, qui n'étaient pas dans le découpage initial. Le tableau de `scope.md` doit être mis à jour en conséquence.

---

## 0. Règles générales (à lire avant toute action)

1. **Ne jamais committer de secret** : clé privée, fichier `.env`, clé d'API RPC. Vérifiez avec `git status` avant chaque commit.
2. **Un commit = un sujet**, et chaque commit est fait après une sous-étape terminée et testée.
3. **Tests avant commit** : la commande de test de la sous-étape doit réussir. Un commit ne doit jamais casser les tests existants.
4. **Pas de tag tant que l'incrément n'est pas complet** : tous les tests, le lint, le build Docker et la CI doivent être verts.
5. **Versions figées** : `package-lock.json` pour Node, `requirements.txt` et `requirements-dev.txt` avec des versions exactes (`==`) pour Python.
6. **APIs documentées** : toute API ou bibliothèque externe utilisée doit être listée dans `docs/api.md`, avec sa version, le lien vers sa documentation officielle et les fonctions utilisées. Consultez la documentation officielle avant d'écrire du code qui l'appelle. Ne devinez jamais une signature de fonction.
7. **Pas de mainnet** : tout déploiement se fait sur Sepolia ou en local. Aucune transaction avec de la valeur réelle.
8. **Messages de commit** : format `type(scope): description`, en anglais, à l'impératif, sans point final, 72 caractères maximum. Le deux-points est suivi d'un espace, sans espace avant. Types autorisés : `feat`, `fix`, `docs`, `setup`, `chore`, `test`, `refactor`.
9. **Langue** : le code et les messages de commit sont en anglais. La documentation dans `docs/` est en français.

---

## 1. Vision

DiplomaChain permet à une université d'enregistrer l'empreinte SHA-256 d'un diplôme sur la blockchain de test Ethereum Sepolia. Un employeur peut ensuite déposer le PDF et vérifier en quelques secondes s'il est authentique, falsifié, révoqué ou inconnu.

Seule l'empreinte est publiée. Le PDF et les données personnelles ne quittent jamais l'environnement contrôlé.

Les cinq fonctionnalités F1 à F5 et les trois scénarios de démonstration sont définis dans `docs/scope.md`.

---

## 2. Architecture

```
                    ┌──────────────────────────┐
   Université  ───▶ │  Next.js (frontend)      │ ◀── Employeur
   (MetaMask)       │  pages Émettre/Vérifier  │
                    └────────┬─────────┬───────┘
                             │         │ ethers.js (signature MetaMask :
                             │         │ émission et révocation)
                  HTTP/JSON  │         ▼
                             │   ┌─────────────────────────────┐
                    ┌────────▼───┐   │ DiplomaRegistry.sol       │
                    │ FastAPI    │   │ sur Sepolia (ou Hardhat   │
                    │ (backend)  │──▶│ local en développement)   │
                    │ - hash     │   └─────────────────────────────┘
                    │ - verify   │   lecture seule via web3.py
                    └────────────┘
```

Principes :

- **Le backend ne détient aucune clé privée de signature.** Il calcule les empreintes, lit la blockchain et compare les résultats. Un risque de sécurité est ainsi évité.
- **L'émission et la révocation sont signées par MetaMask**, dans le navigateur de l'université. Chaque transaction est donc attribuée à un compte précis.
- **Le PDF n'est jamais envoyé à la blockchain.** Il est traité en mémoire par le backend, et rien n'est conservé.

Limite connue, à documenter dans `docs/security.md` : le backend calcule le hash lui-même. Une amélioration future consisterait à calculer le hash dans le navigateur avec `crypto.subtle`.

---

## 3. Arborescence cible

```
diploma-chain/
├── README.md
├── .gitignore
├── .env.example
├── Makefile
├── docker-compose.yml
├── .github/workflows/ci.yml
├── docs/
│   ├── scope.md
│   ├── implementation-plan.md
│   ├── hashing.md
│   ├── contract.md
│   ├── api.md
│   ├── frontend.md
│   ├── testing.md
│   ├── deployment.md
│   ├── security.md
│   └── results.md
├── contracts/                     (Hardhat)
│   ├── package.json
│   ├── package-lock.json
│   ├── hardhat.config.js
│   ├── Dockerfile
│   ├── contracts/DiplomaRegistry.sol
│   ├── scripts/deploy.js
│   ├── scripts/export-abi.js
│   └── test/DiplomaRegistry.test.js
├── backend/                       (FastAPI)
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── Dockerfile
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── hashing.py
│   │   ├── chain.py
│   │   ├── verification.py
│   │   ├── schemas.py
│   │   └── abi/DiplomaRegistry.json   (généré, versionné)
│   ├── scripts/
│   │   ├── generate_samples.py
│   │   └── bench.py
│   └── tests/
│       ├── test_hashing.py
│       ├── test_verification.py
│       ├── test_api.py
│       └── integration/test_scenarios.py
└── frontend/                      (Next.js)
    ├── package.json
    ├── package-lock.json
    ├── Dockerfile
    ├── app/
    │   ├── layout.tsx
    │   ├── page.tsx
    │   ├── issue/page.tsx
    │   ├── verify/page.tsx
    │   └── revoke/page.tsx
    ├── lib/
    │   ├── api.ts
    │   ├── contract.ts
    │   └── status.ts
    └── tests/
        └── status.test.ts
```

---

## 4. Stack et versions

| Composant | Outil | Justification |
|---|---|---|
| Smart contract | Solidity `^0.8.24` | Langage standard d'Ethereum |
| Bibliothèque de contrats | OpenZeppelin Contracts (v5) | Gestion des rôles (`AccessControl`) éprouvée |
| Outil blockchain | Hardhat | Compilation, tests, déploiement, nœud local |
| Lecture blockchain (backend) | web3.py | Lecture seule depuis Python |
| Signature et interface (frontend) | ethers.js v6 | Connexion MetaMask et envoi des transactions |
| Backend | FastAPI + Uvicorn | API typée et documentation OpenAPI automatique |
| Tests backend | pytest, httpx | Tests unitaires et tests de l'API |
| Lint backend | ruff | Qualité de code |
| Frontend | Next.js (App Router, TypeScript) | Interface web |
| Tests frontend | Vitest, Testing Library | Tests des composants et de la logique |
| Conteneurs | Docker, Docker Compose | Environnement reproductible |
| CI | GitHub Actions | Tests automatiques à chaque push |
| Réseau de test | Ethereum Sepolia | Réseau public sans valeur réelle |

Versions : utilisez la version stable actuelle de chaque outil. Vérifiez-la dans la documentation officielle au moment de l'installation et notez-la dans `docs/api.md` (section « Références »). Node.js LTS et Python 3.12 sont recommandés.

---

## 5. Contrat : modèle de données

Le contrat stocke uniquement des données non personnelles.

```solidity
struct Diploma {
    bytes32 documentHash;  // SHA-256 du PDF, sur 32 octets
    address issuer;        // compte de l'université émettrice
    uint64  issuedAt;      // date d'émission (timestamp Unix)
    bool    revoked;       // statut de révocation
    bool    exists;        // distingue un diplôme absent d'un diplôme enregistré
}

mapping(bytes32 => Diploma) private diplomas;  // clé = keccak256(bytes(diplomaId))
```

- **diplomaId** : identifiant pseudonymisé, par exemple `DIP-2026-0001`. Il ne doit **jamais** contenir un nom, une date de naissance ou toute autre donnée personnelle.
- **Erreurs personnalisées** : `EmptyDiplomaId`, `EmptyHash`, `DiplomaAlreadyExists`, `DiplomaNotFound`, `NotIssuer`.
- **Événements** : `DiplomaIssued(bytes32 indexed key, string diplomaId, bytes32 documentHash, address indexed issuer)` et `DiplomaRevoked(bytes32 indexed key, string diplomaId, address indexed issuer)`.

### Règles de statut (backend et interface)

| Ordre | Condition | Statut affiché |
|---|---|---|
| 1 | `exists == false` | **Inconnu** |
| 2 | `revoked == true` | **Révoqué** (prioritaire sur le reste) |
| 3 | hash recalculé ≠ `documentHash` | **Falsifié** |
| 4 | sinon | **Authentique** |

---

## 6. APIs

### 6.1 API REST du backend (FastAPI)

Préfixe : `/api/v1`. La documentation interactive est générée automatiquement sur `/docs` (Swagger UI) et `/openapi.json`. Elle doit rester à jour : chaque schéma est décrit avec Pydantic et chaque route a un `summary` et une description.

| Méthode | Route | Entrée | Sortie | Erreurs |
|---|---|---|---|---|
| GET | `/health` | aucune | `{"status": "ok"}` | jamais |
| POST | `/api/v1/hash` | fichier PDF (multipart) | `{"sha256": "<64 hex>", "size": <octets>}` | 400 fichier non PDF, 413 trop volumineux |
| POST | `/api/v1/verify` | fichier PDF + `diploma_id` (form) | `{"status", "diploma_id", "computed_hash", "onchain_hash", "issuer", "issued_at", "revoked"}` | 400 entrée invalide, 503 blockchain injoignable |
| GET | `/api/v1/diplomas/{diploma_id}` | identifiant | enregistrement on-chain (lecture seule) | 404 si inconnu, 503 blockchain injoignable |

Règles :

- Taille maximale du PDF : **10 Mo**. Le type est validé à partir des octets magiques (`%PDF-` au début du fichier), et non à partir de l'extension ou de l'en-tête `Content-Type`.
- Format d'erreur unique : `{"detail": "message lisible"}`.
- Timeout des appels RPC : **10 secondes**, avec **2 nouvelles tentatives** espacées.
- Le backend ne propose **aucune route d'émission ni de révocation**. Ces opérations passent par MetaMask.

### 6.2 API du contrat (Solidity)

Chaque fonction publique est documentée en NatSpec (`/// @notice`, `@param`, `@return`). Un fichier `docs/contract.md` est généré ou mis à jour à partir de ces commentaires.

| Fonction | Accès | Rôle |
|---|---|---|
| `issueDiploma(string diplomaId, bytes32 documentHash)` | rôle `UNIVERSITY_ROLE` | Enregistre un diplôme |
| `revokeDiploma(string diplomaId)` | émetteur uniquement | Marque le diplôme comme révoqué |
| `getDiploma(string diplomaId)` | public, lecture | Retourne `(documentHash, issuer, issuedAt, revoked, exists)` |
| `grantRole(bytes32 role, address account)` | rôle admin | Autorise une université |

### 6.3 APIs externes

| API ou bibliothèque | Usage | Documentation officielle à consulter |
|---|---|---|
| Solidity | Langage du contrat | https://docs.soliditylang.org |
| OpenZeppelin Contracts | `AccessControl` | https://docs.openzeppelin.com/contracts |
| Hardhat | Compilation, tests, déploiement | https://hardhat.org/docs |
| ethers.js v6 | Frontend, MetaMask | https://docs.ethers.org/v6/ |
| web3.py | Lecture blockchain (backend) | https://web3py.readthedocs.io |
| FastAPI | Backend, OpenAPI | https://fastapi.tiangolo.com |
| Next.js | Frontend | https://nextjs.org/docs |
| MetaMask | Portefeuille | https://docs.metamask.io |
| Fournisseur RPC Sepolia | Accès au nœud Sepolia | documentation du fournisseur choisi (quota, clé, limites) |
| Docker / Compose | Conteneurs | https://docs.docker.com |
| GitHub Actions | CI | https://docs.github.com/actions |

Pour le fournisseur RPC Sepolia, `docs/deployment.md` doit indiquer le nom du fournisseur, la façon d'obtenir une clé, le quota gratuit et la variable d'environnement utilisée (`SEPOLIA_RPC_URL`). La clé ne doit jamais apparaître dans le code.

---

## 7. Incréments et sous-étapes

Pour chaque sous-étape, la commande de test doit réussir avant le commit.

---

### Incrément v0.1.0 : mise en place

#### S0.1 : dépôt, ignore et arborescence

**Fichiers** : `.gitignore`, `README.md`, dossiers `contracts/`, `backend/`, `frontend/`, `docs/`.

**Contenu du `.gitignore`** :

```
.env
.env.*
!.env.example
node_modules/
__pycache__/
*.pyc
.venv/
.pytest_cache/
.coverage
coverage/
contracts/cache/
contracts/artifacts/
frontend/.next/
frontend/out/
.DS_Store
```

**Commandes** :

```bash
git init
git add .gitignore README.md
git commit -m "setup: initialize repository and project structure"
```

**Validation** : `git status` ne liste aucun fichier interdit.

#### S0.2 : périmètre

**Fichiers** : `docs/scope.md` (déjà rédigé).

```bash
git add docs/scope.md
git commit -m "docs(scope): define project perimeter and increments"
```

#### S0.3 : plan d'implémentation

**Fichiers** : `docs/implementation-plan.md` (ce document).

```bash
git add docs/implementation-plan.md
git commit -m "docs(plan): add detailed implementation plan"
```

#### S0.4 : variables d'environnement

**Fichiers** : `.env.example`.

Contenu, sans aucune valeur réelle :

```
# Réseau : "hardhat" pour le développement local, "sepolia" pour le test public
NETWORK=hardhat
SEPOLIA_RPC_URL=
# Clé privée d'un compte de TEST uniquement. Ne jamais la committer.
DEPLOYER_PRIVATE_KEY=
CONTRACT_ADDRESS=
# Backend
RPC_URL=http://127.0.0.1:8545
MAX_UPLOAD_MB=10
# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_CONTRACT_ADDRESS=
NEXT_PUBLIC_CHAIN_ID=31337
```

```bash
git add .env.example
git commit -m "setup(env): add environment variables template"
```

**Tag** : `git tag -a v0.1.0 -m "Increment 1: project setup"` (après S0.4, si les étapes précédentes sont vertes).

---

### Incrément v0.2.0 : hachage

#### S2.1 : environnement Python

**Fichiers** : `backend/requirements.txt` (vide pour l'instant, ou avec les dépendances de base), `backend/requirements-dev.txt` (`pytest`, `ruff`, `httpx`), `backend/pytest.ini`.

```bash
git add backend/requirements.txt backend/requirements-dev.txt backend/pytest.ini
git commit -m "setup(backend): add python dependencies and pytest config"
```

**Validation** : `pip install -r requirements-dev.txt` puis `pytest` ne plante pas (zéro test collecté accepté).

#### S2.2 : module de hachage

**Fichiers** : `backend/app/__init__.py`, `backend/app/hashing.py`.

**Fonctions** :

- `sha256_bytes(data: bytes) -> str` : retourne 64 caractères hexadécimaux en minuscules.
- `sha256_stream(stream: BinaryIO, chunk_size: int = 65536) -> tuple[str, int]` : retourne le hash et la taille, en lisant par blocs.

```bash
git add backend/app/__init__.py backend/app/hashing.py
git commit -m "feat(hash): add SHA-256 hashing for files and streams"
```

#### S2.3 : tests du hachage

**Fichiers** : `backend/tests/test_hashing.py`.

**Cas obligatoires** :

- vecteur connu : `sha256_bytes(b"abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"` ;
- chaîne vide : `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` ;
- un octet modifié produit un hash différent ;
- `sha256_stream` donne le même résultat que `sha256_bytes` pour un fichier de 1 Mo ;
- le hash est toujours de 64 caractères.

```bash
git add backend/tests/test_hashing.py
git commit -m "test(hash): add known-answer and tamper detection tests"
```

**Validation** : `pytest backend/tests` réussit.

#### S2.4 : documentation du hachage

**Fichiers** : `docs/hashing.md` (règles : SHA-256 sur les octets du fichier complet, format hexadécimal en minuscules, limites de la méthode, rôle du sel étudié et non retenu).

```bash
git add docs/hashing.md
git commit -m "docs(hash): document hashing rules and limits"
```

**Tag** : `git tag -a v0.2.0 -m "Increment 2: SHA-256 hashing"`.

---

### Incrément v0.3.0 : registre de base sur la blockchain

#### S3.1 : projet Hardhat

**Fichiers** : `contracts/package.json`, `contracts/hardhat.config.js`, `contracts/package-lock.json`.

Installation : vérifiez la commande d'installation de Hardhat dans sa documentation officielle, puis installez la version stable actuelle avec le plugin toolbox correspondant. Ne fixez pas une version de mémoire.

**Configuration** : réseau `hardhat` par défaut, réseau `sepolia` lu depuis `SEPOLIA_RPC_URL` et `DEPLOYER_PRIVATE_KEY` (variables d'environnement, avec gestion de l'absence de valeur).

```bash
git add contracts/package.json contracts/package-lock.json contracts/hardhat.config.js
git commit -m "setup(contract): add Hardhat project with local and Sepolia networks"
```

**Validation** : `npx hardhat compile` réussit (même sans contrat).

#### S3.2 : contrat DiplomaRegistry (version minimale)

**Fichiers** : `contracts/contracts/DiplomaRegistry.sol`.

**Fonctions** : `issueDiploma` (sans restriction d'accès pour l'instant), `getDiploma`. Événement `DiplomaIssued`. Erreurs `EmptyDiplomaId`, `EmptyHash`, `DiplomaAlreadyExists`. Chaque fonction publique a sa NatSpec.

```bash
git add contracts/contracts/DiplomaRegistry.sol
git commit -m "feat(contract): add diploma registry with issue and read functions"
```

#### S3.3 : tests du contrat

**Fichiers** : `contracts/test/DiplomaRegistry.test.js`.

**Cas obligatoires** :

- émission réussie, puis lecture des champs ;
- événement `DiplomaIssued` émis avec les bons arguments ;
- deuxième émission du même `diplomaId` : revert `DiplomaAlreadyExists` ;
- `diplomaId` vide : revert `EmptyDiplomaId` ;
- hash nul : revert `EmptyHash` ;
- lecture d'un identifiant inconnu : `exists == false`.

```bash
git add contracts/test/DiplomaRegistry.test.js
git commit -m "test(contract): cover issuance, duplicates and invalid inputs"
```

**Validation** : `npx hardhat test` réussit.

#### S3.4 : documentation du contrat

**Fichiers** : `docs/contract.md` (fonctions, événements, erreurs, modèle de données, règles de statut).

```bash
git add docs/contract.md
git commit -m "docs(contract): document registry functions, events and errors"
```

**Tag** : `git tag -a v0.3.0 -m "Increment 3: basic diploma registry"`.

---

### Incrément v0.4.0 : droits d'accès et révocation

#### S4.1 : contrôle d'accès

**Fichiers** : `contracts/contracts/DiplomaRegistry.sol`, `contracts/package.json`, `contracts/package-lock.json`.

- Installer `@openzeppelin/contracts` (vérifiez la version et la documentation sur docs.openzeppelin.com).
- Hériter de `AccessControl`. Définir `UNIVERSITY_ROLE = keccak256("UNIVERSITY_ROLE")`.
- Le déployeur reçoit `DEFAULT_ADMIN_ROLE`. `issueDiploma` exige `onlyRole(UNIVERSITY_ROLE)`.

```bash
git add contracts/contracts/DiplomaRegistry.sol contracts/package.json contracts/package-lock.json
git commit -m "feat(contract): restrict issuance to authorized universities"
```

#### S4.2 : révocation

**Fichiers** : `contracts/contracts/DiplomaRegistry.sol`.

- `revokeDiploma(string diplomaId)` : seul l'émetteur (`issuer`) peut révoquer. Erreurs `DiplomaNotFound` et `NotIssuer`. Événement `DiplomaRevoked`.

```bash
git add contracts/contracts/DiplomaRegistry.sol
git commit -m "feat(contract): add diploma revocation by issuer"
```

#### S4.3 : tests des droits et de la révocation

**Fichiers** : `contracts/test/DiplomaRegistry.test.js`.

**Cas obligatoires** :

- un compte sans rôle ne peut pas émettre (revert avec le rôle manquant) ;
- le compte administrateur peut accorder `UNIVERSITY_ROLE`, et le compte accordé peut émettre ;
- une autre université ne peut pas révoquer le diplôme (revert `NotIssuer`) ;
- l'émetteur révoque : `revoked == true` et événement émis ;
- révoquer un diplôme inexistant : revert `DiplomaNotFound`.

Si un test révèle un défaut, corrigez-le dans un commit séparé `fix(contract): ...`.

```bash
git add contracts/test/DiplomaRegistry.test.js
git commit -m "test(contract): cover roles and revocation"
```

Si une correction a été nécessaire :

```bash
git add contracts/contracts/DiplomaRegistry.sol
git commit -m "fix(contract): describe the corrected behaviour"
```

#### S4.4 : couverture et documentation

**Fichiers** : `docs/contract.md`, `docs/testing.md`.

- Mesurer la couverture avec `solidity-coverage` (vérifiez sa documentation), cible : **au moins 90 %** des lignes.
- Documenter la commande et le résultat dans `docs/testing.md`.

```bash
git add docs/contract.md docs/testing.md
git commit -m "docs(contract): update access control and revocation docs with coverage"
```

**Tag** : `git tag -a v0.4.0 -m "Increment 4: access control and revocation"`.

---

### Incrément v0.5.0 : API backend (FastAPI)

#### S5.1 : dépendances backend

**Fichiers** : `backend/requirements.txt`.

Contenu attendu : `fastapi`, `uvicorn`, `web3`, `python-multipart`, `pydantic` (vérifiez les versions actuelles et figez-les avec `==`).

```bash
git add backend/requirements.txt
git commit -m "setup(backend): pin runtime dependencies"
```

#### S5.2 : export de l'ABI

**Fichiers** : `contracts/scripts/export-abi.js`, `backend/app/abi/DiplomaRegistry.json`.

Le script copie uniquement le champ `abi` du fichier d'artefact Hardhat vers le backend. L'ABI est versionnée, afin que le backend n'ait pas besoin de Node.js.

```bash
git add contracts/scripts/export-abi.js backend/app/abi/DiplomaRegistry.json
git commit -m "chore(contract): export contract ABI for the backend"
```

#### S5.3 : lecture de la chaîne

**Fichiers** : `backend/app/chain.py`.

- Définir une interface `ChainReader` avec une méthode `get_diploma(diploma_id: str) -> DiplomaRecord | None`.
- Implémentation `Web3ChainReader` : connexion à `RPC_URL`, calcul de la clé avec `Web3.keccak(text=diploma_id)`, appel de `getDiploma`, timeout et nouvelles tentatives selon la section 6.1.
- Le contrat est lu avec `CONTRACT_ADDRESS` et l'ABI du dossier `app/abi/`.

```bash
git add backend/app/chain.py
git commit -m "feat(api): add read-only chain reader for DiplomaRegistry"
```

#### S5.4 : logique de vérification

**Fichiers** : `backend/app/verification.py`.

Fonction `verify(record, computed_hash) -> Status` qui applique les règles de statut de la section 5. Le statut est une énumération : `AUTHENTIQUE`, `FALSIFIE`, `REVOQUE`, `INCONNU`.

```bash
git add backend/app/verification.py
git commit -m "feat(api): add verification status rules"
```

#### S5.5 : schémas et routes

**Fichiers** : `backend/app/schemas.py`, `backend/app/main.py`.

- Implémenter les routes de la section 6.1 avec leurs `summary`, leurs descriptions et leurs schémas de réponse.
- Vérifier le type (magic bytes `%PDF-`) et la taille (10 Mo) avant tout calcul.
- Gestionnaire d'erreurs qui renvoie toujours `{"detail": "..."}`.

```bash
git add backend/app/schemas.py backend/app/main.py
git commit -m "feat(api): add hash, verify and diploma endpoints"
```

#### S5.6 : tests de l'API

**Fichiers** : `backend/tests/test_verification.py`, `backend/tests/test_api.py`.

Utilisez un faux `ChainReader` (fake) injecté dans l'application pour les tests unitaires, sans réseau.

**Cas obligatoires** :

- PDF valide : `/hash` renvoie le SHA-256 attendu ;
- fichier non PDF : 400 ;
- fichier de plus de 10 Mo : 413 ;
- `/verify` pour les quatre statuts (authentique, falsifié, révoqué, inconnu) ;
- blockchain injoignable (fake qui lève une erreur) : 503 ;
- `/diplomas/{id}` inconnu : 404.

```bash
git add backend/tests/test_verification.py backend/tests/test_api.py
git commit -m "test(api): cover endpoints and verification statuses with a fake chain"
```

**Validation** : `pytest backend/tests` et `ruff check backend` réussissent.

#### S5.7 : documentation de l'API

**Fichiers** : `docs/api.md`.

- Tableau des routes (section 6.1), exemples `curl` pour chaque route, format des erreurs.
- Lien vers `/docs` (Swagger UI) pour la documentation interactive.
- Section « Références » : tableau des APIs externes (section 6.3), avec version et lien officiel.

```bash
git add docs/api.md
git commit -m "docs(api): document REST endpoints, errors and external references"
```

**Tag** : `git tag -a v0.5.0 -m "Increment 5: FastAPI backend"`.

---

### Incrément v0.6.0 : interface (Next.js)

#### S6.1 : projet Next.js

**Fichiers** : `frontend/` généré avec `create-next-app` (TypeScript, App Router). Consultez la documentation de Next.js pour les options actuelles.

```bash
git add frontend/
git commit -m "setup(frontend): scaffold Next.js app with TypeScript"
```

Ajoutez `frontend/.next/` et `frontend/node_modules/` au `.gitignore` si ce n'est pas déjà fait.

#### S6.2 : logique API et contrat côté navigateur

**Fichiers** : `frontend/lib/api.ts`, `frontend/lib/contract.ts`, `frontend/lib/status.ts`.

- `api.ts` : appels à `/api/v1/hash`, `/api/v1/verify`, `/api/v1/diplomas/{id}`, avec gestion des erreurs.
- `contract.ts` : connexion MetaMask via ethers v6 (`BrowserProvider`), vérification de la chaîne Sepolia (ou Hardhat local), et fonctions `issueDiploma` et `revokeDiploma`.
- `status.ts` : correspondance entre statut et libellé, couleur, message.

```bash
git add frontend/lib/api.ts frontend/lib/contract.ts frontend/lib/status.ts
git commit -m "feat(ui): add API client and MetaMask contract helpers"
```

#### S6.3 : page d'émission

**Fichiers** : `frontend/app/issue/page.tsx`.

Flux : saisie de l'identifiant, dépôt du PDF, appel à `/hash`, transaction `issueDiploma` signée par MetaMask, affichage du hash et du hash de transaction. Le bouton est désactivé tant que MetaMask n'est pas connecté.

```bash
git add frontend/app/issue/page.tsx
git commit -m "feat(ui): add diploma issuance page with MetaMask signing"
```

#### S6.4 : page de vérification

**Fichiers** : `frontend/app/verify/page.tsx`.

Flux : saisie de l'identifiant, dépôt du PDF, appel à `/verify`, affichage du statut avec sa couleur et les deux empreintes.

```bash
git add frontend/app/verify/page.tsx
git commit -m "feat(ui): add verification page with status display"
```

#### S6.5 : page de révocation

**Fichiers** : `frontend/app/revoke/page.tsx`.

Flux : saisie de l'identifiant, transaction `revokeDiploma` signée par MetaMask, message de confirmation.

```bash
git add frontend/app/revoke/page.tsx
git commit -m "feat(ui): add diploma revocation page"
```

#### S6.6 : tests frontend

**Fichiers** : `frontend/tests/status.test.ts`, configuration Vitest.

Tests : correspondance statut → libellé pour les quatre statuts ; comportement de l'API client avec `fetch` simulé (succès, erreur 400, erreur 503).

```bash
git add frontend/tests/ frontend/vitest.config.ts frontend/package.json frontend/package-lock.json
git commit -m "test(ui): add unit tests for status mapping and API client"
```

**Validation** : `npm run lint`, `npm test` et `npm run build` réussissent.

#### S6.7 : documentation de l'interface

**Fichiers** : `docs/frontend.md` (installation, variables d'environnement, configuration de MetaMask sur Sepolia ou Hardhat local, parcours utilisateur).

```bash
git add docs/frontend.md
git commit -m "docs(ui): document frontend setup and user flows"
```

**Tag** : `git tag -a v0.6.0 -m "Increment 6: Next.js interface"`.

---

### Incrément v0.7.0 : Docker et intégration locale

#### S7.1 : script de déploiement local

**Fichiers** : `contracts/scripts/deploy.js`.

Le script déploie `DiplomaRegistry`, accorde `UNIVERSITY_ROLE` au compte de démonstration, puis écrit l'adresse dans `contracts/deployments/<network>.json`.

```bash
git add contracts/scripts/deploy.js
git commit -m "feat(contract): add deployment script with university role setup"
```

#### S7.2 : Dockerfile du backend

**Fichiers** : `backend/Dockerfile`.

- Image `python:3.12-slim`, utilisateur non root, dépendances installées depuis `requirements.txt`, commande `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
- `HEALTHCHECK` sur `/health`.

```bash
git add backend/Dockerfile
git commit -m "chore(docker): add backend Dockerfile"
```

#### S7.3 : Dockerfile du frontend

**Fichiers** : `frontend/Dockerfile`, et l'option de sortie `standalone` dans `frontend/next.config.*` (consultez la documentation Next.js).

- Build multi-étapes, image finale sans les outils de développement, utilisateur non root.

```bash
git add frontend/Dockerfile frontend/next.config.ts
git commit -m "chore(docker): add frontend multi-stage Dockerfile"
```

Le nom du fichier `next.config` dépend du choix fait à S6.1.

#### S7.4 : Docker Compose

**Fichiers** : `docker-compose.yml`, `contracts/Dockerfile`.

Services :

- `chain` : nœud Hardhat local (port 8545) ;
- `deploy` : exécute `deploy.js` sur `chain`, une seule fois ;
- `backend` : dépend de `deploy`, port 8000 ;
- `frontend` : dépend de `backend`, port 3000.

Chaque service a un `healthcheck` et un `restart` adapté. Les variables viennent de `.env`.

```bash
git add docker-compose.yml contracts/Dockerfile
git commit -m "chore(docker): add compose stack with local chain, backend and frontend"
```

**Validation** : `docker compose config` réussit, puis `docker compose up --build` démarre les quatre services.

#### S7.5 : tests d'intégration

**Fichiers** : `backend/tests/integration/test_scenarios.py`, marqueur `integration` dans `pytest.ini`.

Les tests se connectent au nœud Hardhat local, émettent un diplôme avec le compte de démonstration (signature via web3.py, avec le compte de test local), puis vérifient les quatre statuts via l'API.

**Scénarios** : principal (Authentique), falsification (Falsifié), révocation (Révoqué), identifiant inconnu (Inconnu).

```bash
git add backend/tests/integration/test_scenarios.py backend/pytest.ini
git commit -m "test(api): add end-to-end scenarios against the local chain"
```

Ces tests ne tournent pas dans la CI, qui ne dispose pas du nœud local. Ils sont lancés avec `pytest -m integration` après `docker compose up`.

#### S7.6 : commandes d'usage

**Fichiers** : `Makefile`.

Cibles : `make up`, `make test` (contrat, backend, frontend), `make lint`, `make down`.

```bash
git add Makefile
git commit -m "chore: add Makefile with common development commands"
```

#### S7.7 : documentation Docker

**Fichiers** : `docs/deployment.md` (section locale : commandes, ports, variables). Ajoutez la section Sepolia plus tard, lors de S10.1.

```bash
git add docs/deployment.md
git commit -m "docs(docker): document local deployment with compose"
```

**Tag** : `git tag -a v0.7.0 -m "Increment 7: Docker and local integration"`.

---

### Incrément v0.8.0 : intégration continue (CI)

#### S8.1 : workflow GitHub Actions

**Fichiers** : `.github/workflows/ci.yml`.

Déclencheurs : `push` et `pull_request` sur `main`. Quatre jobs :

1. `contracts` : Node LTS, `npm ci`, `npx hardhat compile`, `npx hardhat test`, couverture.
2. `backend` : Python 3.12, `pip install -r requirements-dev.txt`, `ruff check`, `pytest -m "not integration"`.
3. `frontend` : Node LTS, `npm ci`, `npm run lint`, `npm test`, `npm run build`.
4. `docker` : `docker compose build` (sans publication d'image).

Règles : versions d'actions figées (`actions/checkout@v4` et équivalents, à vérifier dans la documentation GitHub Actions), aucun secret requis, cache des dépendances activé.

```bash
git add .github/workflows/ci.yml
git commit -m "chore(ci): add GitHub Actions pipeline for contracts, backend, frontend and docker"
```

#### S8.2 : validation de la CI

Poussez les commits sur GitHub et vérifiez que les quatre jobs sont verts. Si un job échoue, corrigez la cause et committez le correctif :

```bash
git add <fichiers corrigés>
git commit -m "fix(ci): <cause précise>"
```

#### S8.3 : badge et documentation

**Fichiers** : `README.md` (badge de statut CI), `docs/testing.md` (liste des jobs CI et leur équivalent local).

```bash
git add README.md docs/testing.md
git commit -m "docs(readme): add CI badge and document test pipeline"
```

**Tag** : `git tag -a v0.8.0 -m "Increment 8: continuous integration"`.

---

### Incrément v0.9.0 : mesures et jeu de démonstration

#### S9.1 : générateur de diplômes fictifs

**Fichiers** : `backend/scripts/generate_samples.py`, ajout de `reportlab==<version>` dans `requirements-dev.txt`.

Le script crée 10 PDF fictifs (`DIP-2026-0001` à `DIP-2026-0010`) et 10 falsifications : une lettre modifiée, une mention changée, un contenu régénéré. Les noms sont fictifs.

```bash
git add backend/scripts/generate_samples.py backend/requirements-dev.txt
git commit -m "feat(demo): add generator for fictitious diplomas and falsified samples"
```

#### S9.2 : script de mesure

**Fichiers** : `backend/scripts/bench.py`.

Mesures :

- gas consommé par `issueDiploma` (champ `gasUsed` du reçu) ;
- durée de `/verify` sur 10 essais, moyenne et écart-type ;
- taux de détection des 10 falsifications (cible 100 %) et taux de faux « Authentique » (cible 0).

Le script écrit ses résultats au format Markdown.

```bash
git add backend/scripts/bench.py
git commit -m "feat(demo): add benchmark script for gas, latency and detection rate"
```

#### S9.3 : résultats

**Fichiers** : `docs/results.md`.

Exécutez le script, copiez les résultats et ajoutez une interprétation courte : ce que les chiffres signifient, et leurs limites (réseau local, un seul poste).

```bash
git add docs/results.md
git commit -m "docs(results): add benchmark results and interpretation"
```

**Tag** : `git tag -a v0.9.0 -m "Increment 9: demo dataset and metrics"`.

---

### Incrément v1.0.0 : livraison

#### S10.1 : déploiement sur Sepolia (réalisé par l'étudiant)

OpenCode ne doit **pas** gérer la clé privée. L'étudiant renseigne `SEPOLIA_RPC_URL` et `DEPLOYER_PRIVATE_KEY` dans son `.env` local, puis lance :

```bash
cd contracts
npx hardhat run scripts/deploy.js --network sepolia
```

L'adresse obtenue est ensuite notée dans le README et dans `docs/deployment.md`. Le lien vers l'explorateur Sepolia (https://sepolia.etherscan.io) est ajouté.

```bash
git add README.md docs/deployment.md
git commit -m "docs(deploy): record Sepolia contract address and explorer link"
```

#### S10.2 : sécurité et limites

**Fichiers** : `docs/security.md`.

Contenu : modèle de menace, choix de conception (backend sans clé, émission par MetaMask), limites (calcul du hash côté serveur, contrat non audité, pas de vérification d'identité), et pistes d'amélioration.

```bash
git add docs/security.md
git commit -m "docs(security): describe threat model and known limits"
```

#### S10.3 : README final

**Fichiers** : `README.md`.

Sections : présentation, prérequis, installation, lancement avec Docker, lancement sans Docker, tests, architecture (lien vers `docs/`), adresse du contrat, limites du projet.

```bash
git add README.md
git commit -m "docs(readme): write final project documentation"
```

#### S10.4 : rapport et présentation

**Fichiers** : `docs/report.md` (structure : introduction, architecture, implémentation, tests, résultats, limites, conclusion). La rédaction finale revient à l'étudiant.

```bash
git add docs/report.md
git commit -m "docs(report): add final report structure"
```

**Tag** : `git tag -a v1.0.0 -m "Final delivery: DiplomaChain"`.

---

## 8. Checklist de livraison (avant le tag v1.0.0)

- [ ] `docker compose up --build` démarre sans erreur, et les quatre services répondent.
- [ ] `make test` réussit : contrat, backend, frontend.
- [ ] `pytest -m integration` réussit contre le nœud local, pour les quatre statuts.
- [ ] La CI est verte sur le dernier commit.
- [ ] La couverture du contrat est d'au moins 90 %.
- [ ] `docs/api.md` correspond aux routes réelles (comparer avec `/docs`).
- [ ] Toutes les APIs externes utilisées figurent dans `docs/api.md`, avec leur version et leur lien officiel.
- [ ] `git log --oneline` est propre, chaque commit a un type valide et un seul sujet.
- [ ] `git tag` affiche les tags `v0.1.0` à `v1.0.0`, dans l'ordre.
- [ ] Aucun secret dans l'historique : `git log -p | grep -i "private_key"` ne retourne rien.
- [ ] Le README indique comment lancer le projet, depuis une machine vierge.