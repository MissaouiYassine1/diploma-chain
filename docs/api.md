# Documentation des API

## Ollama (serveur local)

- **Version du serveur CLI** : 0.40.25 (version locale installée, vérifiée avec `ollama --version`)
- **Lien vers la documentation officielle** : https://github.com/ollama/ollama/tree/main/docs
- **Fonctions utilisées** : API REST locale `http://127.0.0.1:11434` (`/api/chat`, `/api/tags`) via le client `ChatOllama` ; commandes `ollama list`, `ollama pull`

## ollama (paquet Python)

- **Version** : 0.6.0 (`ollama==0.6.0`)
- **Lien vers la documentation officielle** : https://github.com/ollama/ollama-python
- **Fonctions utilisées** : aucune fonction directe ; dépendance du client `langchain-ollama`

## langchain-ollama

- **Version** : 1.0.1 (`langchain-ollama==1.0.1`)
- **Lien vers la documentation officielle** : https://docs.langchain.com/oss/python/integrations/chat/ollama
- **Fonctions utilisées** : `ChatOllama` (`model`, `temperature`, `base_url`, `invoke`)

## langchain-core

- **Version** : 1.2.0 (`langchain-core==1.2.0`)
- **Lien vers la documentation officielle** : https://docs.langchain.com/oss/python/langchain-core
- **Fonctions utilisées** : contenu des messages `AIMessage` (attribut `content`)

## Modèle utilisé

- **Nom** : `llama3.1:8b`
- **Version** : 8 milliards de paramètres, quantification `Q4_K_M`, digest Ollama `46e0c10c039e`
- **Lien vers la documentation officielle** : https://ollama.com/library/llama3.1
- **Source** : modèle téléchargé via Ollama

## Notebook d'analyse de sécurité

- **nbformat** : 5.10.4 — https://nbformat.readthedocs.io/ — `v4.new_notebook`, `v4.new_markdown_cell`, `v4.new_code_cell`, `write`, `read`
- **nbconvert** : 7.18.0 — https://nbconvert.readthedocs.io/ — exécution headless `--to notebook --execute`
- **nbclient** : 0.10.2 — https://nbclient.readthedocs.io/ — exécution des cellules du notebook
- **pandas** : 2.3.3 — https://pandas.pydata.org/docs/ — `read_json`, `DataFrame`, `to_markdown`
- **matplotlib** : 3.10.9 — https://matplotlib.org/stable/ — `pyplot.bar`, `pyplot.show`
- **ipython** : 9.19.1 — https://ipython.readthedocs.io/ — affichage des tableaux dans le notebook
