# Protocole de comparaison LLM vs agents à règles

> **Révision du harnais.** Le banc a été révisé : une même attaque, réellement exécutée (simulée en
> dry_run, réelle avec `--attack-execute`), est évaluée pour les deux variantes ; la référence est la
> décision du vrai défenseur (`rule_decision`) ; le substitut hors ligne ne lit plus la liste des
> choix. Les résultats versionnés (`notebooks/data/llm_comparison.json`, `agents/data/benchmark/`)
> proviennent de l'ancien harnais et doivent être regénérés avec `--execute` sur Ollama avant d'être
> cités.

## Tâche de chaque agent

- **Attaquant** : choisir le scénario parmi les 4 autorisés (RPC flood, spam de transactions invalides, émission non autorisée, isolement de pair) et ses paramètres.
- **Défenseur** : choisir l'action parmi `restart_node`, `enable_rate_limit`, `confirm_access_control` (constat de contrôle d'accès, sans action sur le nœud, utilisé pour l'émission non autorisée).
- **Contrôleur** : choisir le prochain acteur.

## Métriques

- **Taux de succès par scénario** : une réponse valide dont la décision (scénario choisi et action de défense) est identique à la décision de référence des règles.
- **Taux de réponses valides** : sortie parsable, scénario dans l'ensemble autorisé et action dans l'ensemble autorisé.
- **Nombre d'itérations et durée par run** : deux étapes de décision par run (attaquant puis défenseur) et temps mural mesuré.
- **Reproductibilité** : accord des décisions sur N runs avec la même entrée (fréquence de la décision majoritaire par scénario, puis moyenne des scénarios pour la valeur agrégée).

## Protocole

- `temperature=0`.
- N ≥ 5 runs par variante et par scénario.
- Même attaque pour les deux variantes : à chaque run et pour chaque scénario, une seule attaque est exécutée, puis évaluée par les règles et par le LLM.
- Modèle local unique, un seul poste, petit échantillon.
- Mode `dry_run` par défaut (substitut local déterministe, aucun appel réseau). Il valide le harnais : il réussit par construction et ne mesure pas un LLM.
- `--execute` : interroge Ollama. `--attack-execute` : envoie de vraies attaques, uniquement vers la cible locale `--target`.
- Mode `--execute` réservé à une cible locale (`127.0.0.1` ou `localhost`) ; toute autre cible est refusée.
- Aucun repli silencieux vers les règles dans la variante LLM : une réponse invalide est comptée comme réponse invalide.

## Limites

- Un modèle local (Ollama + llama3.1:8b).
- Un seul poste de travail.
- Petit échantillon statistique.

## Résultats de la comparaison (run du 2026-12-26)

**Modèle** : llama3.1:8b (Ollama local)
**Nombre de runs** : 5 par variante et par scénario
**Date (UTC)** : 2026-12-26T11:11:01
**Machine** : DESKTOP-JL3JTKR (Windows-11-10.0.26300-SP0), Python 3.14.2
**Scénarios testés** : RPC flood, spam de transactions invalides, émission non autorisée, isolement de pair
**Commande** : `python -m agents.benchmark.compare_llm --execute --runs 5 --model llama3.1:8b`
**Source brute** : `agents/data/benchmark/comparison_2026-12-26T12-11-01.json` et `.md`

### Résultats agrégés

| Variante | Taux de succès | Taux réponses valides | Itérations moyennes | Durée moyenne (s) | Reproductibilité |
|---|---|---|---|---|---|
| règles | 100.00% | 100.00% | 2.00 | 0.0000 | 100.00% |
| LLM | 25.00% | 100.00% | 2.00 | 9.1685 | 100.00% |

### Résultats par scénario

| Variante | Scénario | Succès | Réponses valides | Durée moyenne (s) | Reproductibilité |
|---|---|---|---|---|---|
| règles | RPC flood | 100.00% | 100.00% | 0.0000 | 100.00% |
| règles | spam de transactions invalides | 100.00% | 100.00% | 0.0000 | 100.00% |
| règles | émission non autorisée | 100.00% | 100.00% | 0.0000 | 100.00% |
| règles | isolement de pair | 100.00% | 100.00% | 0.0000 | 100.00% |
| LLM | RPC flood | 0.00% | 100.00% | 26.3025 | 100.00% |
| LLM | spam de transactions invalides | 0.00% | 100.00% | 2.6606 | 100.00% |
| LLM | émission non autorisée | 0.00% | 100.00% | 3.0811 | 100.00% |
| LLM | isolement de pair | 100.00% | 100.00% | 4.6296 | 100.00% |

## Interprétation

Sur ce run, les deux variantes produisent 100 % de réponses valides (sortie parsable et valeur dans l'ensemble autorisé) et sont parfaitement reproductibles par scénario avec `temperature=0` (5 décisions identiques sur 5 runs).

En revanche, l'accord avec la décision de référence des règles chute à 25 % pour la variante LLM. Le modèle local choisit le bon scénario pour le RPC flood et l'isolement de pair, mais confond le spam avec le RPC flood et l'émission non autorisée avec l'isolement de pair. Pour l'action, il retrouve 3 décisions sur 4. La variante LLM reste donc valide et reproductible, mais peu fiable sur cet échantillon. Elle est aussi beaucoup plus lente : environ 9,2 s par run contre une durée négligeable pour les règles (temps mesuré sous la milliseconde).

Ces résultats doivent être interprétés avec prudence :

- **Petit échantillon** : 5 runs par scénario et variante ; des échantillons plus larges seraient nécessaires pour tirer des conclusions statistiquement significatives.
- **Un seul modèle** : le résultat dépend du modèle spécifique `llama3.1:8b` ; d'autres modèles pourraient présenter des performances différentes.
- **Un seul poste de travail** : les durées dépendent de la machine et ne sont pas généralisables.
- **Scénarios simplifiés** : le banc d'essai compare uniquement le choix du scénario et de l'action de défense, sans exécuter les attaques ni les défenses réelles.
- **Référence arbitraire** : les actions de défense attendues par les règles (`enable_rate_limit` pour RPC flood et spam, `restart_node` pour émission non autorisée et isolement de pair) sont celles du banc d'essai, pas une vérité terrain externe.
