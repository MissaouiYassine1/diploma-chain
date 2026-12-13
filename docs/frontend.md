# Interface Frontend (Next.js)

## Installation

1. **Installer les dépendances** :

   ```bash
   npm install
   # ou
   yarn install
   ```

2. **Configuration des variables d'environnement** :

   Copier `.env.example` vers `.env` et ajuster les valeurs :

   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   NEXT_PUBLIC_CONTRACT_ADDRESS=
   NEXT_PUBLIC_CHAIN_ID=31337
   ```

3. **Lancer le serveur de développement** :

   ```bash
   npm run dev
   ```

   L'application sera accessible sur `http://localhost:3000`.

## Configuration de MetaMask

L'application nécessite MetaMask pour les opérations d'émission et de révocation :

1. Installer l'extension MetaMask sur le navigateur
2. Ajendre le réseau **Ethereum Sepolia** (ou utiliser Hardhat local avec chainId 31337)
3. Importer un compte de test avec desETH gratuits
4. Ce compte sera utilisé comme "université" émettrice de diplômes

Le contrat `DiplomaRegistry` doit avoir le rôle `UNIVERSITY_ROLE` attribué au compte connecté.

## Parcours Utilisateur

### Page d'émission (/issue)

1. Saisir un identifiant de diplôme (ex: `DIP-2026-0001`)
2. Téléverser un fichier PDF (maximum 10 Mo, doit commencer par `%PDF-`)
3. Cliquer sur "Connecter MetaMask" si aucun compte n'est connecté
4. Cliquer sur "Émettre" pour :
   - Calculer le hash SHA-256 du PDF
   - Envoyer une transaction `issueDiploma` signée par MetaMask
   - Afficher le hash calculé et le hash de transaction

### Page de vérification (/verify)

1. Saisir un identifiant de diplôme
2. Téléverser un fichier PDF à vérifier
3. Cliquer sur "Vérifier" pour :
   - Calculer le hash SHA-256 du PDF uploadé
   - Comparer avec le hash stocké sur la blockchain
   - Afficher le statut avec couleur et message :
     - **Authentique** (vert) : hash correspond, diplôme non révoqué
     - **Falsifié** (rouge) : hash différent de celui sur chaîne
     - **Révoqué** (violet) : diplôme marqué comme révoqué
     - **Inconnu** (gris) : identifiant introuvable sur la blockchain
   - Afficher les détails : hash calculé, hash on-chain, émetteur, date d'émission, statut de révocation

### Page de révocation (/revoke)

1. Saisir un identifiant de diplôme
2. Cliquer sur "Connecter MetaMask" si aucun compte n'est connecté
3. Cliquer sur "Révoquer" pour :
   - Envoyer une transaction `revokeDiploma` signée par MetaMask
   - Le compte doit être l'émetteur original du diplôme
   - Afficher un message de confirmation

## Structure des composants

- `app/issue/page.tsx` - Page d'émission de diplôme
- `app/verify/page.tsx` - Page de vérification de diplôme
- `app/revoke/page.tsx` - Page de révocation de diplôme
- `lib/api.ts` - Client API pour les appels backend (/hash, /verify, /diplomas/{id})
- `lib/contract.ts` - helpers MetaMask et interaction contrat (connectWallet, getProvider, issueDiploma, revokeDiploma)
- `lib/status.ts` - correspondance statut ↔ libellé, couleur, message

## Build de production

```bash
npm run build
```

L'application peut être démarrée en mode production avec `npm start`.

## Tests

Lancez les tests Vitest :

```bash
npm test
```

Tous les tests (statut mapping + API client mocked) doivent passer avant le commit.