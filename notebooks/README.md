# Notebook d'analyse de sécurité - DiplomaChain

## Ordre d'exécution

1. Installer les dépendances :
   ```bash
   pip install -r agents/requirements-notebook.txt
   ```
2. Placer les données versionnées dans `notebooks/data/` (fichiers CSV ou JSON).
3. Générer le notebook :
   ```bash
   python -m agents.reporting.build_notebook --execute
   ```
4. Exécuter le notebook avec nbclient (optionnel) :
   ```bash
   nbconvert --to notebook --execute notebooks/security_analysis.ipynb
   ```

## Installation

Les dépendances principales sont :
- **Python** 3.12 ou supérieur
- **Jupyter** / **nbclient** pour l'exécution notebook
- **Ollama** et **llama3.1:8b** pour les sections agents LLM
- **Pandas** et **Matplotlib** pour les tableaux et graphiques

## Note importante

Ce notebook est conçu pour être exécuté de manière reproductible en mode dry-run
sans réseau, sans Docker et sans Ollama. Les sections qui lisent depuis
`docs/` ou `notebooks/data/` utilisent des fichiers versionnés du dépôt.
L'exécution avec `--execute` génère le notebook à partir de ces sources.
