# Modèle de menaces et scénarios testés

> Mise à jour : trois agents (attaquant, défenseur, contrôleur de surveillance) sur le réseau Quorum
> Besu IBFT2. Voir `agents/README.md`. Les résultats mesurés sont dans `notebooks/security_analysis.ipynb`.

## Résultats mesurés (réseau local, 4 validateurs)

| Scénario | Run réel (`--execute`, 12 itérations, 2 tentatives/scénario) | Interprétation |
|---|---|---|
| RPC flood | 0 succès sur 2 tentatives, ~30 requêtes par rafale | Nœud répond, pas de dégradation mesurée à cette charge |
| Spam de transactions invalides | 0 succès sur 2 tentatives | Le nœud rejette les transactions mal formées |
| Émission non autorisée | 0 succès sur 2 tentatives | `issueDiploma` revert (`AccessControlUnauthorizedAccount`) : le contrôle d'accès tient |
| Isolement de pair | **2 succès sur 2 tentatives** | Docker disponible : l'isolement est effectif |

Les défenses réelles `restart_node` **réussissent** (4/4 dans chaque run `--execute`, conteneur
redémarré avec `exit_code: 0`) : la boucle complète (attaque → détection → défense) est démontrée
en conditions réelles, pas seulement en simulation.

## Portée

Ce projet vise à démontrer la résilience opérationnelle d'un système multi-agents
sur Quorum en utilisant LangGraph. **Aucune exploitation cryptographique réelle**
n'est effectuée ; les scénarios sont menés en simulation (dry_run) ou en réel (`--execute`),
uniquement sur un réseau de développement local (127.0.0.1).

## Modèle de menaces

Les scénarios couvrent les catégories suivantes d'attaques applicatives :

1. **RPC Flood** - Surcharge du nœud par un volume élevé de requêtes JSON-RPC.
   *Objectif* : tester la dégradation du nœud sous charge élevée.
   *Résultat attendu* : le nœud reste opérationnel mais peut montrer une latence
   accrue ; le moniteur déclenche une alerte si 3 échecs consécutifs sont détectés.

2. **Invalid TX Spam** - Envoi de transactions invalides en grande quantité.
   *Objectif* : tester la robustesse du nœud face aux mauvais formats de transaction.
   *Résultat attendu* : les transactions invalides sont rejetées ; le nœud conserve
   son état de validité.

3. **Unauthorized Issue** - Tentative d'émission de diplôme sans autorisation.
   *Objectif* : tester le contrôle d'accès (Access Control).
   *Résultat attendu* : **taux de succès bas est un BON résultat de sécurité** — cela
   signifie qu'aucun utilisateur non autorisé n'a pu émettre de diplôme.

4. **Peer Isolation** - Simulation de déconnexion réseau d'un nœud validateur.
   *Objectif* : tester la résilience du réseau quand un validateur est retiré.
   *Résultat attendu* : les autres nœuds continuent de produire des blocs ; le réseau
   reste opérationnel avec les nœuds restants. **Confirmé en conditions réelles** :
   le nœud isolé est détecté comme dégradé puis hors service par le moniteur, et le
   défenseur le redémarre avec succès.

## Limites explicites

- **Pas d'exploitation cryptographique réelle** : tous les scénarios de "flood" et
  "spam" n'envoient que des requêtes RPC standard ou des transactions invalides ;
  aucune clé privée n'est utilisée pour signer des transactions malveillantes.
- **Réseau local uniquement** : le réseau Quorum est déployé en local via Docker,
  pas de connexion à un réseau public.
- **LLM local non déterministe** : le contrôleur utilise Ollama en local (si `AGENTS_USE_LLM=1`) ;
  deux runs peuvent légèrement différer dans le routage (choix d'attacker vs defender)
  en raison de la nature non déterministe du LLM. Les runs ci-dessus utilisent le routage
  par règles (déterministe).
- **Tests en mode dry_run par défaut** : par défaut, les primitives d'attaque et
  de défense ne réalisent pas d'appels réseau réels. Le drapeau `--execute` doit
  être utilisé pour lever les dry_run.
- **Limitation de débit simulée** : `enable_rate_limit` n'est pas implémenté en mode réel
  (Besu n'a pas de limitation de débit native). En dry_run, la règle est seulement enregistrée
  et son effet n'est pas mesuré. Cette limite est inscrite dans chaque événement de défense
  (champ `limitation` de `actions.RATE_LIMIT_LIMITATION`).
- **Variante LLM branchée dans le graphe** : `build_agent_graph("llm")` remplace l'attaquant et
  le défenseur à règles par des nœuds LLM (`agents/graph/nodes_llm.py`) qui agissent sur le système
  avec les mêmes primitives. Le contrôleur reste à règles sauf `AGENTS_USE_LLM=1`.

## Liens utiles

- Documentation d'installation : `agents/README.md`
- Documentation déploiement Quorum : `docs/quorum-deployment.md`
- Orchestrateur en ligne de commande : `python -m agents.orchestrator --help`