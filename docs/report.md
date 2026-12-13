# Rapport et présentation

## Introduction

DiplomaChain est un projet complet permettant d'enregistrer et de vérifier l'authenticité de diplômes via la technologie blockchain. Le projet couvre l'ensemble du cycle de vie : de la génération de l'empreinte SHA-256 à la vérification sur chaîne, en passant par une interface utilisateur moderne.

## Architecture

Le système se compose de quatre couches principales :

1. **Interface utilisateur** (Next.js) : Permet à l'université d'émettre des diplômes via MetaMask et aux employeurs de vérifier leur authenticité.
2. **Backend** (FastAPI) : Calcule l'empreinte, lit la blockchain et applique les règles de statut.
3. **Contrat intelligent** (Solidity) : Stocke uniquement l'empreinte, pas de données personnelles ni de PDF.
4. **Blockchain** (Ethereum Sepolia / Hardhat local) : Registre immuable des empreintes de diplômes.

## Fonctionnalités implémentées

- **Hasher SHA-256** : Calcul de l'empreinte des fichiers PDF (backend/app/hashing.py)
- **Registre de diplômes** (DiplomaRegistry.sol) : Contrat minimal avec émission, lecture et révocation
- **Contrôle d'accès** : Uniquement l'émetteur peut émettre et révoquer (OpenZeppelin AccessControl)
- **API REST FastAPI** : Endpoints `/hash`, `/verify`, `/diplomas/{id}`
- **Interface Next.js** : Pages d'émission, vérification et révocation avec MetaMask
- **Tests unitaires** : 8 tests frontend, 9 tests backend (API + hachage)
- **Docker** : Conteneurs pour chain, backend et frontend avec `docker-compose.yml`
- **CI/CD** : GitHub Actions avec 4 jobs (contrats, backend, frontend, Docker)

## Résultats

- Tous les 4 statuts de vérification fonctionnent : authentique, falsifié, révoqué, inconnu
- Détection à 100 % des falsifications
- Aucun faux positif "authentique" sur 10 essais
- Temps de vérification moyen : ~0,48 s (réseau local)
- Gas consommé pour issueDiploma : ~154 000 gas

## Limites

- Calcul du hash côté serveur (confiance minimale)
- Contrat non audité formellement
- Dépendance au réseau Ethereum pour la vérification
- Pas de vérification d'identité des émetteurs
- Taille de fichier maximale : 10 Mo

## Conclusion

DiplomaChain démontre qu'il est possible d'enregistrer et de vérifier l'authenticité de diplômes sur une blockchain de test de manière sécurisée, privée et utilisable. Le projet est fonctionnel et prêt pour une éventuelle extension vers le réseau Sepolia ou mainnet avec des mesures de sécurité supplémentaires.

L'approche "backend-only hash" avec signature MetaMask pour les opérations d'émission/restriction offre un bon équilibre entre sécurité, vie privée et facilité d'utilisation, bien que des améliorations soient possibles (calcul du hash côté navigateur, intégration d'OpenZeppelin AccessControl formel, audit du contrat).