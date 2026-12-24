# Notebook d'analyse de sécurité - Inventaire des artefacts

Cette section liste les artefacts et sources à inclure dans le notebook Jupyter exécutable et reproductibile `notebooks/security_analysis.ipynb`.

## 1. Hachage SHA-256

- **Fichier source** : `backend/app/hashing.py`
- **Sortie attendue** : Calcul de l'empreinte SHA-256 des fichiers PDF, documentée dans `docs/hashing.md`

## 2. Registre et contrôle d'accès

- **Fichier source** : `contracts/`, documentation dans `docs/contract.md`
- **Contenu** : Contrat intelligent `DiplomaRegistry.sol` avec émission, lecture et révocation
- **Règles de statut** :
  | Ordre | Condition | Statut |
  |---|---|---|
  | 1 | `exists == false` | **Inconnu** |
  | 2 | `revoked == true` | **Révoqué** (prioritaire) |
  | 3 | hash recalculé ≠ `documentHash` | **Falsifié** |
  | 4 | sinon | **Authentique** |

## 3. API de vérification

- **Fichier source** : `docs/api.md`
- **Endpoints** : `/hash`, `/verify`, `/diplomas/{id}`
- **Statuts** : authentique, falsifié, révoqué, inconnu

## 4. Mesures de performance

- **Fichier source** : `backend/scripts/bench.py`
- **Documentation** : `docs/results.md`
- **Contenu** : Temps de vérification moyen (~0,48 s sur réseau local), gas consommé (~154 000 gas pour issueDiploma)

## 5. Agents à règles

- **Fichier source** : `agents/`, documentation dans `docs/security-agents.md`
- **Contenu** : Comportement des agents basés sur des règles pour le choix des scénarios et des défenses

## 6. Agents LLM et comparaison

- **Fichier source** : `agents/benchmark/`, `docs/llm-comparison.md`
- **Contenu** : Résultats de la comparaison LLM vs règles (taux de succès, réponses valides, durée, reproductibilité)
- **Méthodologie** : N ≥ 5 runs par variante et par scénario, temperature=0, même graine de scénario

## 7. Générateur de notebook

- **Fichier source** : `agents/reporting/build_notebook.py`
- **Commande** : `python -m agents.reporting.build_notebook --execute`
- **Sortie** : `notebooks/security_analysis.ipynb`

---

**Ordre d'exécution** :
1. Installer les dépendances (`requirements-notebook.txt`)
2. Placer les données dans `notebooks/data/` (fichiers CSV/JSON versionnés)
3. Exécuter `python -m agents.reporting.build_notebook --execute`
4. Vérifier l'exécution sans erreur via `nbclient`
