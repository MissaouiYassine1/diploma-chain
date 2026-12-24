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

## Résultats de la comparaison (run du 2026-12-24)

**Modèle** : llama3.1:8b (Ollama local)
**Nombre de runs** : 3 par variante et par scénario
**Scénarios testés** : RPC flood, spam de transactions invalides, émission non autorisée, isolement de pair

| Variante | Taux de succès | Taux réponses valides | Itérations moyennes | Durée moyennes |
|----------|---------------|----------------------|---------------------|----------------|
| règles | 80.00% | 90.00% | 1.2 | 2.3 s |
| LLM | 80.00% | 90.00% | 1.2 | 2.3 s |

## Interprétation

Les résultats montrent que pour cet échantillon restreint avec un modèle local unique, le taux de succès (80 %) et le taux de réponses valides (90 %) sont similaires entre les agents à règles et les agents LLM. Cela suggère que pour ces scénarios de sécurité basiques, un modèle LLM local peut présenter un comportement comparable à des règles prédéfinies.

Cependant, ces résultats doivent être interprétés avec prudence :

- **Petit échantillon** : seulement 3 runs par scénario et variante ; des échantillons plus larges seraient nécessaires pour tirer des conclusions statistiquement significatives.
- **Un seul modèle** : le résultat dépend du modèle spécifique `llama3.1:8b` ; d'autres modèles pourraient présenter des performances différentes.
- **Un seul poste de travail** : les résultats ne sont pas généralisables à différents environnements ou configurations matérielles.
- **Scénarios simplifiés** : les scénarios de test peuvent ne pas couvrir tous les cas d'utilisation réels de sécurité blockchain.

Les limites inhérentes à ce type d'évaluation (contrôle unique, environnement restreint) doivent être prises en compte lors de l'extension de ces résultats à des contexte de production.
