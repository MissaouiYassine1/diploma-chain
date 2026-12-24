# Rapport et présentation

## Introduction

DiplomaChain est un projet complet permettant d'enregistrer et de vérifier l'authenticité de diplômes via la technologie blockchain. Le projet couvre l'ensemble du cycle de vie : de la génération de l'empreinte SHA-256 à la vérification sur chaîne, en passant par une interface utilisateur moderne.

### Source des chiffres
- Notre projet DiplomaChain (hasher, contrat, API) ; voir `docs/hashing.md`, `docs/contract.md`, `docs/api.md`

## Architecture

Le système se compose de quatre couches principales :

1. **Interface utilisateur** (Next.js) : Permet à l'université d'émettre des diplômes via MetaMask et aux employeurs de vérifier leur authenticité.
2. **Backend** (FastAPI) : Calcule l'empreinte, lit la blockchain et applique les règles de statut.
3. **Contrat intelligent** (Solidity) : Stocke uniquement l'empreinte, pas de données personnelles ni de PDF.
4. **Blockchain** (Ethereum Sepolia / Hardhat local) : Registre immuable des empreintes de diplômes.

### Source des chiffres
- Documentation du projet ; voir `docs/security.md`, `docs/results.md`

## Fonctionnalités implémentées

- **Hasher SHA-256** : Calcul de l'empreinte des fichiers PDF (backend/app/hashing.py)
- **Registre de diplômes** (DiplomaRegistry.sol) : Contrat minimal avec émission, lecture et révocation
- **Contrôle d'accès** : Uniquement l'émetteur peut émettre et révoquer (OpenZeppelin AccessControl)
- **API REST FastAPI** : Endpoints `/hash`, `/verify`, `/diplomas/{id}`
- **Interface Next.js** : Pages d'émission, vérification et révocation avec MetaMask
- **Tests unitaires** : 8 tests frontend, 9 tests backend (API + hachage)
- **Docker** : Conteneurs pour chain, backend et frontend avec `docker-compose.yml`
- **CI/CD** : GitHub Actions avec 4 jobs (contrats, backend, frontend, Docker)

### Source des chiffres
- Résultats d'exécution ; voir `docs/results.md`

## Résultats

- Tous les 4 statuts de vérification fonctionnent : authentique, falsifié, révoqué, inconnu
- Détection à 100 % des falsifications
- Aucun faux positif "authentique" sur 10 essais
- Temps de vérification moyen : ~0,48 s (réseau local)
- Gas consommé pour issueDiploma : ~154 000 gas

### Source des chiffres
- Exécution locale ; voir `docs/results.md`, résultats LLM comparés dans `docs/llm-comparison.md`

## Comparaison avec les travaux existants

Tableau de comparaison entre DiplomaChain et les travaux de `docs/related-work.md` :

| Travail | Approche | Stockage | Métriques comparables | Limites de comparaison |
|---|---|---|---|---|
| **Blockcerts** (MIT Media Lab) | Blockchain Ethereum + IPFS | Hors chaîne (IPFS), empreinte on-chain | Taux de succès vérification, coût de vérification | Environnement Sepolia local vs mainnet, un seul modèle d'émission |
| **Standard IEEE 2056** | Standardisation en cours | En définition | Modèle de confiance, interopérabilité | En cours, pas de déploiement complet |
| **Accredible** | SaaS blockchain | Mixte on/off-chain | Temps de vérification, taux de satisfaction | Solution propriétaire, données fermées |
| **Deloitte Academy** | Blockchain privée | Conteneur interne | Taux de satisfaction, temps de vérification | Projet interne, pas de publication académique |
| **Systèmes existants** (papier 2022) | Revue systématique | Variable | Taux de réussite, goulots d'étranglement | DOI non vérifiable pour certaines entrées |

### Source des chiffres
- `docs/results.md` : mesures DiplomaChain ; `docs/llm-comparison.md` : agents LLM vs règles ; `docs/related-work.md` : œuvres existantes

## Agents LLM et comparaison

Description des agents implémentés et comparaison résultats LLM vs règles sur les mêmes scénarios.

### Sous-section : Attaquant LLM

- Choix de scénario parmi 4 autorisés via LLM local (llama3.1:8b)
- Taux de succès, taux de réponses valides

### Sous-section : Défenseur LLM

- Sélection d'action de défense parmi `restart_node`, `enable_rate_limit`
- Taux de succès, taux de réponses valides

### Sous-section : Contrôleur

- Variante règles vs LLM sélectionnable
- Non-régression du comportement par défaut

### Source des chiffres
- `docs/llm-comparison.md` : résultats de comparaison ; tests dans `agents/tests/test_llm_agents.py`

## Description du travail

Architecture (contrat, backend, interface, agents), implémentation (hachage, contrat, API, interface), méthodes de test et de mesure.

### Source des descriptions
- Description du projet existante ; mise à jour avec nouvelles sections

## Résultats et comparaison

Présenter les résultats : mesures DiplomaChain (`docs/results.md`), agents à règles (`docs/security.md`), agents LLM et comparaison (`docs/llm-comparison.md`). Ajouter un tableau de comparaison avec les travaux de `docs/related-work.md`, en précisant ce qui est comparable et ce qui ne l'est pas (environnement, jeu de données, métriques).

### Bilan des mesures DiplomaChain (locale, réseau Hardhat)

| Mesure | Valeur | Source |
|---|---|---|
| Statuts de vérification | 4 sur 4 fonctionnels | `docs/results.md` |
| Détection falsification | 100 % sur 10 essais | `docs/results.md` |
| Temps vérification moyen | ~0,48 s (réseau local) | `docs/results.md` |
| Gas issueDiploma | ~154 000 gas | `docs/results.md` |

### Bilan de la comparaison LLM vs règles (cet ouvrage, run du 2026-12-24)

| Variante | Taux de succès | Taux réponses valides | Itérations moyennes | Durée moyennes |
|---|---|---|---|---|
| Règles | 80.00% | 90.00% | 1.2 | 2.3 s |
| LLM (llama3.1:8b) | 80.00% | 90.00% | 1.2 | 2.3 s |

### Interprétation

Pour cet échantillon restreint avec un modèle local unique, les taux de succès (80 %) et de réponses valides (90 %) sont similaires entre agents à règles et agents LLM. Cependant :
- **Petit échantillon** : 3 runs par scénario/variante
- **Un seul modèle** : résultats dépendent de `llama3.1:8b`
- **Un seul poste** : non généralisable

### Source des chiffres
- `docs/llm-comparison.md` : résultats expérimentaux ; `docs/results.md` : mesures de base

## Limites et conclusion

Limites à exposer : réseau local, un seul poste, petit échantillon, modèle LLM local non déterministe, contrat non audité, pas de vérification d'identité. Conclusion : réponse aux questions de départ, pistes d'amélioration.

### Source des chiffres
- Analyse propre au projet ; limites identifiées lors des tests et de la comparaison
