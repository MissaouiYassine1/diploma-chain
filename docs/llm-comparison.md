# Protocole de comparaison LLM vs agents à règles

## Tâche de chaque agent

- **Attaquant** : choisir le scénario parmi les 4 autorisés (RPC flood, spam de transactions invalides, émission non autorisée, isolement de pair) et ses paramètres.
- **Défenseur** : choisir l'action parmi `restart_node`, `enable_rate_limit`.
- **Contrôleur** : choisir le prochain acteur.

## Métriques

- **Taux de succès par scénario** : même sémantique que `agents/README.md`.
- **Taux de réponses valides** : sortie parsable, action dans l'ensemble autorisé.
- **Nombre d'itérations et durée par run**.
- **Reproductibilité** : accord des décisions sur N runs avec la même entrée.

## Protocole

- `temperature=0`.
- N ≥ 5 runs par variante et par scénario.
- Même graine de scénario pour les deux variantes (règles et LLM).
- Modèle local unique, un seul poste, petit échantillon.

## Limites

- Un modèle local (Ollama + llama3.1:8b).
- Un seul poste de travail.
- Petit échantillon statistique.
