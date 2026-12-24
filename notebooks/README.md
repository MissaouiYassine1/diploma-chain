# Notebook d'analyse de sécurité - DiplomaChain

## Contenu des données versionnées

Le dossier `notebooks/data/` contient les instantanés utilisés par le notebook :

- `hashing.json` : vecteurs SHA-256 issus de `backend/app/hashing.py` ;
- `verification_rules.json` : règles de statut et endpoints de l'API ;
- `benchmark_results.json` : mesures de `docs/results.md` ;
- `agents_rules.json` : décisions de référence des agents à règles ;
- `llm_comparison.json` : sortie du banc d'essai `agents/benchmark/compare_llm.py`.

## Ordre d'exécution

1. Installer les dépendances figées :
   ```bash
   pip install -r agents/requirements-notebook.txt
   ```
2. Générer le notebook à partir des données versionnées :
   ```bash
   python -m agents.reporting.build_notebook --execute
   ```
3. Exécuter le notebook sans réseau ni Docker :
   ```bash
   python -m nbconvert --to notebook --execute --inplace notebooks/security_analysis.ipynb
   ```

## Installation

Les dépendances principales sont :

- **Python** 3.12 ou supérieur
- **nbformat**, **nbconvert** et **nbclient** pour la génération et l'exécution
- **pandas** et **Matplotlib** pour les tableaux et graphiques

Ollama n'est pas requis pour exécuter le notebook : la comparaison LLM est lue
depuis l'instantané versionné. Pour régénérer cet instantané sur la machine
locale :

```bash
python -m agents.benchmark.compare_llm --execute --runs 5 --model llama3.1:8b
```

## Note importante

Le notebook est conçu pour être exécuté de manière reproductible sans réseau,
sans Docker et sans Ollama. Toutes les sections lisent des fichiers versionnés
du dépôt (`notebooks/data/`) et non des services en ligne.
