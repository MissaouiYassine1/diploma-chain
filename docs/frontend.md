# Interface (Next.js)

## Pages

- `/issue` : université. Choisit un identifiant et un PDF ; le backend calcule l'empreinte, puis MetaMask signe `issueDiploma`.
- `/verify` : employeur. Dépose un PDF et un identifiant ; affiche le statut et les deux empreintes.
- `/revoke` : université émettrice. Signe `revokeDiploma`.

## Variables (build)

Les variables `NEXT_PUBLIC_*` sont figées au moment du build : après un changement, relancez `docker compose up --build`.

| Variable | Rôle |
|---|---|
| `NEXT_PUBLIC_API_URL` | URL du backend vue depuis le navigateur (`http://localhost:8000`) |
| `NEXT_PUBLIC_CONTRACT_ADDRESS` | Adresse de `DiplomaRegistry` |
| `NEXT_PUBLIC_CHAIN_ID` | 31337 (local) ou 11155111 (Sepolia) |

## Tests

`npm test` (Vitest) : correspondance des statuts et client API (fetch simulé).
