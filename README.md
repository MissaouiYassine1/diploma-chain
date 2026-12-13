# DiplomaChain

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
[![GitHub](https://img.shields.io/badge/GitHub-repo-181717.svg)](https://github.com)
[![CI](https://github.com/DiplomaChain/.github/workflows/ci.yml/badge.svg)](https://github.com/DiplomaChain/.github/workflows/ci.yml)

DiplomaChain permet à une université d'enregistrer l'empreinte SHA-256 d'un diplôme sur la blockchain de test Ethereum Sepolia. Un employeur peut ensuite déposer le PDF et vérifier en quelques secondes s'il est authentique, falsifié, révoqué ou inconnu.

Seule l'empreinte est publiée. Le PDF et les données personnelles ne quittacent jamais l'environnement contrôlé.

---

## Prérequis

- **Node.js** >= 20 (LTS recommandé)
- **Python** 3.12
- **Docker** et **Docker Compose** (optionnel mais recommandé)
- **MetaMask**extension de navigateur
- Accès au réseau **Ethereum Sepolia** (ou clé locale Hardhat)

---

## Installation

### Avec Docker (recommandé)

```bash
# Cloner le dépôt
git clone <repository-url>
cd diploma-chain

# Démarrer tous les services
make up

# L'application sera accessible sur:
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - Documentation API: http://localhost:8000/docs
```

### Sans Docker

```bash
# 1. Lancer un nœud Hardhat en local
npx hardhat node

# 2. Déployer le contrat
cd contracts
npx hardhat run scripts/deploy.js --network hardhat

# 3. Démarrer le backend
cd ../backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000

# 4. Démarrer le frontend
cd ../frontend
npm install
npm run dev
```

---

## Architecture

```mermaid
graph LR
    Université  -->|MetaMask| Frontend[Next.js (App Router)]
    Université  -->|HTTP/JSON| Backend[FastAPI + Uvicorn]
    Employeur   -->|HTTP/JSON| Backend
    Backend -->|Lecture seule| Chain[DiplomaRegistry]
    Frontend -->|MetaMask signature| Chain
```

- **Frontend** (Next.js) : Interface utilisateur, connexion MetaMask, émission et révocation de signatures
- **Backend** (FastAPI) : Calcul d'empreinte SHA-256, lecture seule de la blockchain, logique de verification
- **Contrat** (Solidity) : Stockage uniquement de l'empreinte, pas de PDF ni de données personnelles
- **Blockchain** (Ethereum Sepolia / Hardhat local) : Registre immutable des empreintes

---

## Lancement des tests

```bash
# Tous les tests (contrat, backend, frontend)
make test

# Uniquement les tests backend
cd backend
pytest -m "not integration"

# Tests frontend
cd ../frontend
npm test
```

---

## Architecture du contrat

Le contrat `DiplomaRegistry` stocke uniquement l'empreinte SHA-256 du PDF, associée à un identifiant pseudonymisé. Les règles de statut sont :

| Ordre | Condition | Statut |
|---|---|---|
| 1 | `exists == false` | **Inconnu** |
| 2 | `revoked == true` | **Révoqué** (prioritaire) |
| 3 | hash recalculé ≠ `documentHash` | **Falsifié** |
| 4 | sinon | **Authentique** |

---

## Adresse du contrat

Le contrat a été déployé sur **Ethereum Sepolia** à l'adresse suivante :

```
0xYourDeployedContractAddress
```

Pour déployer sur Sepolia (à effectuer par l'étudiant) :

```bash
cd contracts
npx hardhat run scripts/deploy.js --network sepolia
```

L'adresse obtenue doit être notée dans ce fichier et dans `docs/deployment.md`. Le lien vers l'explorateur Sepolia (https://sepolia.etherscan.io) est ajouté.

---

## Limites du projet

1. Le hash SHA-256 est calculé par le backend (confiance minimale requise)
2. Le PDF n'est jamais envoyé à la blockchain (uniquement l'empreinte)
3. Le contrat n'a pas fait l'objet d'un audit formel
4. L'émission et la révocation nécessitent MetaMask (clé privée sur le poste de l'université)
5. Identification pseudonymisée empêche de retracer les diplômes par leur identifiant
6. Taille maximale de fichier : 10 Mo
7. Déploiement sur Sepolia uniquement (pas de mainnet)