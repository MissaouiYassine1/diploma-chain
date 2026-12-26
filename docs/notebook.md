# Notebook d'analyse de sécurité - Inventaire des artefacts

Cette section liste les artefacts et sources inclus dans le notebook Jupyter exécutable et reproductible `notebooks/security_analysis.ipynb`. Toutes les données lues par le notebook sont versionnées dans `notebooks/data/` (fichiers JSON), ce qui permet une exécution hors ligne, sans Docker et sans Ollama.

## 1. Hachage SHA-256

- **Fichier source** : `backend/app/hashing.py`
- **Documentation** : `docs/hashing.md`
- **Instantané versionné** : `notebooks/data/hashing.json` (vecteurs `abc`, chaîne vide, `abc` modifié)
- **Sortie attendue** : recalcul du SHA-256 avec `hashlib` et comparaison aux valeurs attendues, avec vérification de la détection de falsification

## 2. Registre et contrôle d'accès

- **Fichier source** : `contracts/`, documentation `docs/implementation-plan.md`
- **Instantané versionné** : `notebooks/data/verification_rules.json`
- **Contenu** : contrat intelligent `DiplomaRegistry.sol` avec émission, lecture et révocation
- **Règles de statut** :
  | Ordre | Condition | Statut |
  |---|---|---|
  | 1 | `exists == false` | **Inconnu** |
  | 2 | `revoked == true` | **Révoqué** (prioritaire) |
  | 3 | hash recalculé ≠ `documentHash` | **Falsifié** |
  | 4 | sinon | **Authentique** |

## 3. API de vérification

- **Documentation** : `docs/api.md`
- **Instantané versionné** : `notebooks/data/verification_rules.json` (section `endpoints`)
- **Endpoints** : `/hash`, `/verify`, `/diplomas/{id}`, `/health`
- **Statuts** : authentique, falsifié, révoqué, inconnu

## 4. Mesures de performance

- **Fichier source** : `backend/scripts/bench.py`
- **Documentation** : `docs/results.md`
- **Instantané versionné** : `notebooks/data/benchmark_results.json`
- **Contenu** : temps de vérification moyen (~0,48 s sur réseau local), gas consommé (~154 000 gas pour `issueDiploma`), taux de détection (10/10 falsifications, 0 faux positif)

## 5. Agents à règles

- **Fichiers source** : `agents/defender/actions.py`, `agents/benchmark/compare_llm.py`
- **Instantané versionné** : `notebooks/data/agents_rules.json`
- **Contenu** : décisions de référence des règles (scénario → action de défense autorisée)

## 6. Agents LLM et comparaison

- **Fichiers source** : `agents/attacker/llm_agent.py`, `agents/defender/llm_agent.py`, `agents/graph/`, `agents/benchmark/`
- **Documentation** : `docs/llm-comparison.md`
- **Instantané versionné** : `notebooks/data/llm_comparison.json` (copie de la sortie réelle `agents/data/benchmark/comparison_2026-12-26T12-11-01.json`, Ollama llama3.1:8b, attaques simulées)
- **Contenu** : tableaux agrégé et par scénario (taux de succès, réponses valides, durée, reproductibilité) et graphiques (taux de succès et durée moyenne par scénario)
- **Méthodologie** : 5 runs par variante et par scénario, `temperature=0`, même contexte de scénario pour les deux variantes, mode `--execute` sur Ollama local (`127.0.0.1`)

## 7. Générateur de notebook

- **Fichier source** : `agents/reporting/build_notebook.py`
- **Commande** : `python -m agents.reporting.build_notebook --execute`
- **Sortie** : `notebooks/security_analysis.ipynb`
- **Test** : `agents/tests/test_notebook.py` exécute le notebook avec `nbconvert --execute`

---

**Ordre d'exécution** :
1. Installer les dépendances figées (`agents/requirements-notebook.txt`)
2. Vérifier la présence des données versionnées dans `notebooks/data/`
3. Générer le notebook : `python -m agents.reporting.build_notebook --execute`
4. Exécuter le notebook : `python -m nbconvert --to notebook --execute --inplace notebooks/security_analysis.ipynb`
