# DiplomaChain - Agents de sécurité LangGraph

## Installation

1. Installer Ollama et tirer le modèle :
   ```bash
   ollama pull llama3.1:8b
   ollama serve
   ```

2. Installer les dépendances :
   ```bash
   pip install -r agents/requirements.txt
   ```

3. Démarrer le réseau Quorum (Phase A) :
   ```bash
   cd infra/quorum
   docker compose -f docker-compose.quorum.yml up -d
   ```

4. Vérifier que les nœuds répondent :
   ```bash
   ./infra/quorum/check_network.sh
   ```

## Lancement de l'orchestrateur

```bash
# Mode simulation (dry_run par défaut, pas d'attaque réelle)
python -m agents.orchestrator --max-iterations 6

# Mode exécutoire (lève les dry_run, à utiliser avec précaution)
python -m agents.orchestrator --max-iterations 6 --execute
```

## Schéma de l'état (GraphState)

L'état partagé transmis entre tous les nœuds du graphe LangGraph contient :
- `messages` : historique conversationnel
- `latest_monitor_metrics` : dernier snapshot lu depuis events.jsonl
- `attack_history` : scénarios déjà joués + résultats
- `defense_history` : actions déjà prises
- `next_actor` : "attacker" | "defender" | "end"
- `iteration_count` : compteur actuel
- `max_iterations` : plafond d'itérations

## Diagramme Mermaid du graphe

```mermaid
stateGraph
    supervisor --> attacker --> supervisor
    supervisor --> defender --> supervisor
    supervisor --> END
```

## Débogage

- Consulter `agents/data/events.jsonl` pour les événements agents
- Consulter `agents/data/run_summary.json` pour le résumé d'exécution
- Utiliser `./infra/quorum/check_network.sh` pour la santé du réseau