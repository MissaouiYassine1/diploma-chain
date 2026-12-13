# DiplomaChain

Vérification d'authenticité de diplômes par blockchain (projet pédagogique).

Une université enregistre l'empreinte SHA-256 d'un diplôme sur la blockchain. Un employeur dépose le PDF et obtient le statut **authentique**, **falsifié**, **révoqué** ou **inconnu**. Seule l'empreinte est publiée : le PDF et les données personnelles ne quittent jamais l'environnement contrôlé.

> Projet pédagogique. Ne pas utiliser avec de vraies données de diplômes ni sur le réseau principal d'Ethereum.

---

## Prérequis

- **Docker Desktop** (Windows : backend WSL2 activé), recommandé.
- Sans Docker : Node.js 22 (LTS), Python 3.12, et MetaMask dans le navigateur.

---

## Lancer le projet avec Docker

Depuis la racine du projet, dans PowerShell :

```powershell
# 1. Créer le fichier de configuration (une seule fois)
Copy-Item .env.example .env

# 2. Lancer la stack (nœud blockchain, déploiement, backend, frontend)
docker compose down
docker compose up --build
```

Le premier lancement prend plusieurs minutes (téléchargement des images et installation des dépendances). Quand tout est prêt, le service `deploy` affiche :

```
DiplomaRegistry deployed to: 0x5FbDB2315678afecb367f032d93F642f64180aa3
UNIVERSITY_ROLE granted to: 0x...
```

Puis les adresses suivantes répondent :

| Service | Adresse | Description |
|---|---|---|
| Frontend | http://localhost:3000 | Interface (émettre, vérifier, révoquer) |
| Backend | http://localhost:8000 | API REST |
| Documentation API | http://localhost:8000/docs | Swagger, généré automatiquement |
| Nœud blockchain | http://localhost:8545 | JSON-RPC du réseau local |

Pour arrêter : `docker compose down`.

> **Important** : relancez toujours avec `docker compose down` avant `up`. Sinon le déploiement n'est pas refait sur une chaîne vide et les adresses ne correspondent plus.

Si le service `deploy` signale une adresse différente de `CONTRACT_ADDRESS`, copiez l'adresse affichée dans `.env` (deux variables : `CONTRACT_ADDRESS` et `NEXT_PUBLIC_CONTRACT_ADDRESS`), puis relancez `docker compose up --build`.

### Configurer MetaMask (réseau local)

1. Ajoutez un réseau : URL RPC `http://127.0.0.1:8545`, identifiant de chaîne `31337`, symbole `ETH`.
2. Importez une clé privée du nœud : les clés des comptes de test sont affichées dans les logs du service `chain` (`docker compose logs chain`). Ces clés sont publiques et valables uniquement en local.
3. Le premier compte est le compte déployeur, qui a le rôle d'université.

---

## Tests

Avec Docker :

```powershell
# Tests unitaires du backend
docker compose --profile test build backend-test
docker compose --profile test run --rm --no-deps backend-test

# Tests d'intégration contre la stack en cours d'exécution
docker compose --profile test run --rm --no-deps backend-test pytest -m integration
```

Sans Docker :

```bash
cd contracts && npx hardhat test          # contrat (Hardhat)
cd backend && pytest -m "not integration" # backend (FastAPI)
cd frontend && npm test                   # frontend (Vitest)
```

Sous Linux ou macOS, `make test` enchaîne les trois. Le `Makefile` contient aussi `make up` et `make down`.

---

## Architecture

```
Université ──MetaMask──▶ Frontend (Next.js) ──signature──▶ DiplomaRegistry (Ethereum)
                              │                                   ▲
                              │ HTTP/JSON                         │ lecture seule
                              ▼                                   │
                         Backend (FastAPI) ───────────────────────┘
                         (calcul SHA-256, statut)
```

- **Contrat** (`contracts/`) : `DiplomaRegistry`, stocke l'empreinte, l'émetteur, la date et le statut de révocation. Les émissions sont réservées aux comptes avec `UNIVERSITY_ROLE`. Documentation : `docs/contract.md`.
- **Backend** (`backend/`) : calcule l'empreinte, lit la blockchain et applique les règles de statut. Il ne détient aucune clé privée. Documentation : `docs/api.md` et `/docs`.
- **Frontend** (`frontend/`) : pages d'émission, de vérification et de révocation. Les transactions sont signées par MetaMask. Documentation : `docs/frontend.md`.

### Règles de statut

| Ordre | Condition | Statut |
|---|---|---|
| 1 | Diplôme absent du registre | `inconnu` |
| 2 | Diplôme révoqué | `revoque` (prioritaire) |
| 3 | Empreinte du PDF différente de celle enregistrée | `falsifie` |
| 4 | Sinon | `authentique` |

---

## Déploiement sur Sepolia

Le déploiement sur le réseau de test public est une étape manuelle, réalisée avec votre propre clé de test. Voir `docs/deployment.md`.

---

## Limites

1. Le hash SHA-256 est calculé par le backend : il faut lui faire confiance. Une amélioration consisterait à calculer le hash dans le navigateur.
2. Le PDF n'est jamais envoyé à la blockchain : seule l'empreinte l'est.
3. Le contrat n'a pas fait l'objet d'un audit de sécurité.
4. L'émission et la révocation nécessitent MetaMask ; la clé privée reste sur le poste de l'université.
5. Les identifiants sont pseudonymisés, mais ne doivent jamais contenir de donnée personnelle.
6. Taille maximale d'un PDF : 10 Mo.
7. Réseau de test uniquement (Hardhat local, Sepolia).
