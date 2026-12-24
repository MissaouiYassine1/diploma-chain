# Documentation des API

## API REST du backend

Documentation interactive générée par FastAPI : http://localhost:8000/docs (et `/openapi.json`).

Préfixe : `/api/v1`. Format d'erreur : `{"detail": "message"}`.

| Méthode | Route | Entrée | Sortie | Erreurs |
|---|---|---|---|---|
| GET | `/health` | aucune | `{"status": "ok"}` | jamais |
| POST | `/api/v1/hash` | fichier PDF (multipart `file`) | `{"sha256", "size"}` | 400 pas un PDF, 413 trop volumineux |
| POST | `/api/v1/verify` | `file` (PDF) et `diploma_id` (formulaire) | `status`, `diploma_id`, `computed_hash`, `onchain_hash`, `issuer`, `issued_at`, `revoked` | 400 identifiant invalide ou PDF invalide, 413, 503 blockchain inaccessible |
| GET | `/api/v1/diplomas/{diploma_id}` | identifiant | même structure, sans comparaison de PDF | 404 inconnu, 503 blockchain inaccessible |

Valeurs de `status` : `authentique`, `falsifie`, `revoque`, `inconnu`.

### Exemples

```bash
curl -F "file=@diplome.pdf" http://localhost:8000/api/v1/hash

curl -F "diploma_id=DIP-2026-0001" -F "file=@diplome.pdf" http://localhost:8000/api/v1/verify

curl http://localhost:8000/api/v1/diplomas/DIP-2026-0001
```

### Règles

- Taille maximale : `MAX_UPLOAD_MB` (10 par défaut). Le type est vérifié sur les octets `%PDF-`, pas sur l'extension.
- Le backend ne signe aucune transaction : l'émission et la révocation passent par MetaMask.

### Références externes

| API | Version | Documentation |
|---|---|---|
| FastAPI | 0.168.0 | https://fastapi.tiangolo.com |
| web3.py | 8.0.0 | https://web3py.readthedocs.io |
| Hardhat | 3.x | https://hardhat.org/docs |
| ethers.js | 6.x | https://docs.ethers.org/v6/ |
| OpenZeppelin Contracts | 5.6.1 | https://docs.openzeppelin.com/contracts |
| Next.js | 16.5.1 | https://nextjs.org/docs |

## Ollama (serveur local)

- **Version du serveur CLI** : 0.40.25 (version locale installée, vérifiée avec `ollama --version`)
- **Lien vers la documentation officielle** : https://github.com/ollama/ollama/tree/main/docs
- **Fonctions utilisées** : API REST locale `http://127.0.0.1:11434` (`/api/chat`, `/api/tags`) via le client `ChatOllama` ; commandes `ollama list`, `ollama pull`

## ollama (paquet Python)

- **Version** : 0.6.0 (`ollama==0.6.0`)
- **Lien vers la documentation officielle** : https://github.com/ollama/ollama-python
- **Fonctions utilisées** : aucune fonction directe ; dépendance du client `langchain-ollama`

## langchain-ollama

- **Version** : 1.0.1 (`langchain-ollama==1.0.1`)
- **Lien vers la documentation officielle** : https://docs.langchain.com/oss/python/integrations/chat/ollama
- **Fonctions utilisées** : `ChatOllama` (`model`, `temperature`, `base_url`, `invoke`)

## langchain-core

- **Version** : 1.2.0 (`langchain-core==1.2.0`)
- **Lien vers la documentation officielle** : https://docs.langchain.com/oss/python/langchain-core
- **Fonctions utilisées** : contenu des messages `AIMessage` (attribut `content`)

## Modèle utilisé

- **Nom** : `llama3.1:8b`
- **Version** : 8 milliards de paramètres, quantification `Q4_K_M`, digest Ollama `46e0c10c039e`
- **Lien vers la documentation officielle** : https://ollama.com/library/llama3.1
- **Source** : modèle téléchargé via Ollama

## Notebook d'analyse de sécurité

- **nbformat** : 5.10.4 — https://nbformat.readthedocs.io/ — `v4.new_notebook`, `v4.new_markdown_cell`, `v4.new_code_cell`, `write`, `read`
- **nbconvert** : 7.18.0 — https://nbconvert.readthedocs.io/ — exécution headless `--to notebook --execute`
- **nbclient** : 0.10.2 — https://nbclient.readthedocs.io/ — exécution des cellules du notebook
- **pandas** : 2.3.3 — https://pandas.pydata.org/docs/ — `read_json`, `DataFrame`, `to_markdown`
- **matplotlib** : 3.10.9 — https://matplotlib.org/stable/ — `pyplot.bar`, `pyplot.show`
- **ipython** : 9.19.1 — https://ipython.readthedocs.io/ — affichage des tableaux dans le notebook
