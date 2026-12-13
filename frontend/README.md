# Frontend DiplomaChain

Interface Next.js 16 (App Router) / React 19 / Tailwind CSS 4.

| Page | Rôle |
|---|---|
| `/` | Accueil |
| `/issue` | Université : calcule l'empreinte via le backend puis signe `issueDiploma` dans MetaMask |
| `/verify` | Employeur : dépose un PDF et un identifiant, affiche le statut |
| `/revoke` | Université émettrice : signe `revokeDiploma` |

## Commandes

```bash
npm ci            # installer les dépendances
npm run dev       # serveur de développement (http://localhost:3000)
npm run lint      # ESLint
npm test          # Vitest
npm run build     # build de production (sortie "standalone")
```

## Variables d'environnement

Figées au moment du build (`NEXT_PUBLIC_*`) : après modification, relancez le build.

| Variable | Défaut | Rôle |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | URL du backend vue du navigateur |
| `NEXT_PUBLIC_CONTRACT_ADDRESS` | — | Adresse de `DiplomaRegistry` |
| `NEXT_PUBLIC_CHAIN_ID` | `31337` | `31337` (local) ou `11155111` (Sepolia) |

## Organisation

- `app/` : pages et layout.
- `components/` : `Notice` (messages d'erreur/succès) et classes Tailwind partagées (`ui.ts`).
- `lib/api.ts` : client du backend. `lib/contract.ts` : interactions MetaMask/ethers. `lib/status.ts` : libellés et couleurs des statuts.
- `tests/` : tests Vitest (statuts et client API avec `fetch` simulé).
