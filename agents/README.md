# Agents de sécurité DiplomaChain (LangGraph)

Trois agents coopèrent sur le réseau Quorum (Besu IBFT2) pour tester sa résilience :

| Agent | Rôle | Module |
|---|---|---|
| **1. Attaquant** | Exécute les 4 scénarios du modèle de menaces (RPC flood, spam de transactions invalides, émission non autorisée, isolement de pair) | `attacker/` |
| **2. Défenseur** | Limite le débit, redémarre un nœud en panne, constate le contrôle d'accès | `defender/` |
| **3. Contrôleur** | Surveille les nœuds à chaque passage, lève des alertes, décide qui agit ensuite | `graph/nodes_controller.py`, `monitor/` |

```
START → controller ──▶ attacker ──▶ controller
                   ├─▶ defender ──▶ controller
                   └─▶ END   (après max_iterations)
```

## Installation

```bash
python -m venv .venv && source .venv/bin/activate        # Windows : .venv\Scripts\Activate.ps1
pip install -r agents/requirements.txt                    # versions figées
```

LLM optionnel : `ollama pull llama3.1:8b`, puis `AGENTS_USE_LLM=1` pour que le contrôleur demande au modèle
le prochain acteur. Sans Ollama, le routage est déterministe (règles) et ne fait aucun appel réseau.

## Lancer le réseau Quorum

Voir [`infra/quorum/README.md`](../infra/quorum/README.md). Les agents ciblent par défaut
`http://127.0.0.1:20000, 20002, 20004, 20006` ; `AGENTS_NODE_URLS` les remplace.

## Lancer les agents

```bash
# Simulation (dry_run, défaut) : aucune requête réelle
python -m agents.orchestrator --max-iterations 12

# Actions réelles : uniquement sur 127.0.0.1 / localhost (refusé sinon)
export CONTRACT_ADDRESS=0x…          # pour le scénario d'émission non autorisée
python -m agents.orchestrator --max-iterations 12 --execute

# Surveillance seule
python -m agents.monitor.monitor_agent --interval 5 --cycles 20
```

Chaque run est archivé dans `agents/data/runs/<run_id>/` (`events.jsonl`, `summary.json`).

## Sémantique de `success`

- `rpc_flood` : réussi si des requêtes échouent (nœud saturé).
- `invalid_tx_spam` : réussi si le nœud accepte une transaction invalide (validation défaillante).
- `unauthorized_issue` : réussi si l'émission n'est pas refusée. **Échec = bon résultat** : le contrôle d'accès tient.
- `peer_isolation` : réussi si le redémarrage du validateur réussit (Docker requis).

En dry_run, les résultats suivent le modèle de menaces (flood, spam et isolement réussissent, le contrôle d'accès tient).

## Limites connues

- `enable_rate_limit` n'est pas implémenté en mode réel : Besu n'a pas de limitation de débit native.
- `peer_isolation` et `restart_node` réels nécessitent Docker et les noms de conteneurs du compose.
- Le routage LLM n'est pas déterministe ; le routage par règles l'est.

## Tests

```bash
cd agents && pytest tests
```

Les tests n'utilisent ni Ollama ni le réseau (faux nœuds, serveur RPC local, ports fermés).

## Notebook d'analyse

```bash
pip install -r agents/requirements-notebook.txt
python -m agents.reporting.build_quorum_notebook --execute   # notebooks/quorum_security_analysis.ipynb
```

Le notebook Quorum embarque toutes les données des runs et le scénario de diplômes sur Quorum.
Le notebook reproductible hors ligne `notebooks/security_analysis.ipynb` est généré par
`agents.reporting.build_notebook` à partir des instantanés versionnés de `notebooks/data/`
(voir `docs/notebook.md`).
