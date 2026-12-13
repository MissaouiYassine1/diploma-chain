# DiplomaChain : Périmètre du projet

## 1. Vision

DiplomaChain permet à une université d'enregistrer l'empreinte SHA-256 d'un diplôme sur la blockchain de test Ethereum Sepolia. Un employeur peut ensuite déposer le PDF et vérifier en quelques secondes s'il est authentique, falsifié, révoqué ou inconnu.

Seule l'empreinte est publiée. Le PDF et les données personnelles ne quittent jamais l'environnement contrôlé.

Les cinq fonctionnalités F1 à F5 et les trois scénarios de démonstration sont définis ci-dessous.

## 2. Fonctionnalités du contrat intelligent (F1-F5)

| Code | Fonctionnalité |
|------|----------------|
| **F1** | Enregistrement de l'empreinte SHA-256 d'un diplôme sur Sepolia |
| **F2** | Vérification du statut d'un diplôme (authentique, falsifié, révoqué, inconnu) |
| **F3** | Révocation d'un diplôme par son émetteur |
| **F4** | Contrôle d'accès : seule l'université autorisée peut émettre |
| **F5** | Modèle de données minimale : hash, émetteur, timestamp, statut |

## 3. Scénarios de démonstration

| Scénario | Description |
|----------|-------------|
| **D1** | Université émet un diplôme → employeur le vérifie → statut **Authentique** |
| **D2** | Quelqu'un modifie le PDF → vérification → statut **Falsifié** |
| **D3** | Université révoque un diplôme → vérification → statut **Révoqué** |

## 4. Incréments planifiés

Le projet est découpé en incréments v0.1.0 à v1.0.0 comme décrit dans `docs/implementation-plan.md`. Chaque increment ajoute une couche de fonctionnalité :
- v0.1.0 : Structure du dépôt
- v0.2.0 : Hachage SHA-256
- v0.3.0 : Registre de base sur la blockchain
- v0.4.0 : Droits d'accès et révocation
- v0.5.0 : API backend FastAPI
- v0.6.0 : Interface Next.js
- v0.7.0 : Conteneurs Docker et intégration locale
- v0.8.0 : Intégration continue (CI)
- v0.9.0 : Mesures et jeu de démonstration
- v1.0.0 : Livraison finale