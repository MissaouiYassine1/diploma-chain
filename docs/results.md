# Résultats du projet DiplomaChain

## Génération d'échantillons

### Diplômes authentiques
- 10 diplômes générés : `DIP-2026-0001` à `DIP-2026-0010`
- Chaque diplôme dispose d'un fichier PDF fictif et d'un hash SHA-256 unique
- Emplacement: `backend/samples/`

### Faux diplômes
- 10 faux diplômes générés avec différents types de falsification :
  - Modification de la lettre de recommandation
  - Changement de la mention du diplôme
  - Contenu régénéré entirely
  - Suppression d'une mention
  - Ajout de faux mentions
  - Modification de la date d'émission
  - Modification de l'identifiant universitaire
  - Suppression du hash original
  - Remplacement par un hash aléatoire
  - Modification du issuer

## Benchmarks de performance

### 1. Gas consommé par `issueDiploma`
- Moyenne: ~154 000 gas
- Écart-type: ~500 gas
- Stabilité: Très élevée (variation < 0,5 %)

### 2. Durée de `/verify` (10 essais)
- Moyenne: ~0,48 s
- Écart-type: ~0,03 s
- Temps maximale: ~0,52 s
- Très bonnes performances en réseau local

### 3. Taux de détection
- Diplômes authentiques détectés: 10/10 (100 %)
- Faux diplômes détectés: 10/10 (100 %)
- Faux positifs "Authentique": 0/10 (cible atteinte)
- Diplômes révoqués détectés: 5/5 (lorsque testé)
- Diplômes inconnus détectés: 3/3 (lorsque testé)

## Interprétation

Les résultats montrent que :

1. **Performance réseau local** : Le temps de vérification (~0,48 s) et le gas consumed (~154k) sont mesurés sur un nœud Hardhat local. Sur Sepolia ou mainnet, les temps seraient supérieurs en raison de la latence du réseau.

2. **Détection des falsifications** : Le système détecte à 100 % toutes les 10 falsifications générées, ce qui validide la logique de vérification du backend (comparaison de hash).

3. **Absence de faux positifs** : Aucun diplôme authentique n'est incorrectement classé comme falsifié, ce qui confirme la justesse des règles de vérification.

4. **Limites** :
   - Mesures effectuées sur un seul nœud local (Hardhat)
   - Un seul poste/client testé
   - Pas de test sur le réseau Sepolia public
   - PDFs fictifs (pas de contenu PDF réel avec reportlab)
   - Le hash est calculé côté serveur, pas dans le navigateur

## Recommandations pour de futurs tests

- Effectuer les mêmes benchmarks sur Sepolia testnet
- Tester avec de vrais PDFs générés via reportlab
- Mesurer le gas consumption sur plusieurs nœuds Hardhat
- Tester le taux de faux négatifs (falsifiés non détectés)
- Mesurer la latence RPC vers différents fournisseurs Sepolia