# Contrat DiplomaRegistry

Source : `contracts/contracts/DiplomaRegistry.sol` (Solidity 0.8.28, OpenZeppelin 5.6.1).

## Modèle de données

| Champ | Type | Description |
|---|---|---|
| `documentHash` | bytes32 | SHA-256 du PDF |
| `issuer` | address | Université émettrice |
| `issuedAt` | uint64 | Timestamp Unix d'émission |
| `revoked` | bool | Diplôme révoqué |
| `exists` | bool | Diplôme enregistré |

La clé de stockage est `keccak256(bytes(diplomaId))`. L'identifiant (par exemple `DIP-2026-0001`) doit être pseudonymisé.

## Fonctions

| Fonction | Accès | Erreurs possibles |
|---|---|---|
| `issueDiploma(string diplomaId, bytes32 documentHash)` | `UNIVERSITY_ROLE` | `EmptyDiplomaId`, `EmptyHash`, `DiplomaAlreadyExists`, `AccessControlUnauthorizedAccount` |
| `revokeDiploma(string diplomaId)` | émetteur d'origine uniquement | `DiplomaNotFound`, `NotIssuer` |
| `getDiploma(string diplomaId)` | public (lecture) | aucune : un diplôme inconnu renvoie `exists = false` |
| `grantRole(bytes32 role, address account)` | administrateur | héritée d'AccessControl |

## Événements

- `DiplomaIssued(bytes32 indexed key, string diplomaId, bytes32 documentHash, address indexed issuer)`
- `DiplomaRevoked(bytes32 indexed key, string diplomaId, address indexed issuer)`

## Tests

`contracts/test/DiplomaRegistry.test.js` couvre les rôles, les doublons, les entrées vides, la lecture d'un diplôme inconnu, et la révocation par un tiers.
