# API REST du backend

Documentation interactive générée par FastAPI : http://localhost:8000/docs (et `/openapi.json`).

Préfixe : `/api/v1`. Format d'erreur : `{"detail": "message"}`.

| Méthode | Route | Entrée | Sortie | Erreurs |
|---|---|---|---|---|
| GET | `/health` | aucune | `{"status": "ok"}` | jamais |
| POST | `/api/v1/hash` | fichier PDF (multipart `file`) | `{"sha256", "size"}` | 400 pas un PDF, 413 trop volumineux |
| POST | `/api/v1/verify` | `file` (PDF) et `diploma_id` (formulaire) | `status`, `diploma_id`, `computed_hash`, `onchain_hash`, `issuer`, `issued_at`, `revoked` | 400 identifiant invalide ou PDF invalide, 413, 503 blockchain inaccessible |
| GET | `/api/v1/diplomas/{diploma_id}` | identifiant | même structure, sans comparaison de PDF | 404 inconnu, 503 blockchain inaccessible |

Valeurs de `status` : `authentique`, `falsifie`, `revoque`, `inconnu`.

## Exemples

```bash
curl -F "file=@diplome.pdf" http://localhost:8000/api/v1/hash

curl -F "diploma_id=DIP-2026-0001" -F "file=@diplome.pdf" http://localhost:8000/api/v1/verify

curl http://localhost:8000/api/v1/diplomas/DIP-2026-0001
```

## Règles

- Taille maximale : `MAX_UPLOAD_MB` (10 par défaut). Le type est vérifié sur les octets `%PDF-`, pas sur l'extension.
- Le backend ne signe aucune transaction : l'émission et la révocation passent par MetaMask.

## Références externes

| API | Version | Documentation |
|---|---|---|
| FastAPI | 0.168.0 | https://fastapi.tiangolo.com |
| web3.py | 8.0.0 | https://web3py.readthedocs.io |
| Hardhat | 3.x | https://hardhat.org/docs |
| ethers.js | 6.x | https://docs.ethers.org/v6/ |
| OpenZeppelin Contracts | 5.6.1 | https://docs.openzeppelin.com/contracts |
| Next.js | 16.5.1 | https://nextjs.org/docs |
