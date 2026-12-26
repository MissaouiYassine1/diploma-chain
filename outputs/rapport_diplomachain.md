# Rapport et présentation

## Introduction

DiplomaChain est un projet complet permettant d'enregistrer et de vérifier l'authenticité de diplômes via la technologie blockchain. Le projet couvre l'ensemble du cycle de vie : de la génération de l'empreinte SHA-256 à la vérification sur chaîne, en passant par une interface utilisateur moderne, des agents d'analyse de sécurité et un notebook reproductible.

### Source des chiffres
- Documentation du projet ; voir `docs/hashing.md`, `docs/api.md`, `docs/security.md`

## Architecture

Le système se compose de cinq couches principales :

1. **Interface utilisateur** (Next.js) : Permet à l'université d'émettre des diplômes via MetaMask et aux employeurs de vérifier leur authenticité.
2. **Backend** (FastAPI) : Calcule l'empreinte, lit la blockchain et applique les règles de statut.
3. **Contrat intelligent** (Solidity) : Stocke uniquement l'empreinte, pas de données personnelles ni de PDF.
4. **Blockchain** (Ethereum Sepolia / Hardhat local) : Registre immuable des empreintes de diplômes.
5. **Agents et notebook** : Agents à règles et variante LLM locale (Ollama), banc d'essai comparatif (`agents/benchmark/compare_llm.py`) et notebook d'analyse de sécurité (`notebooks/security_analysis.ipynb`).

### Source des chiffres
- Documentation du projet ; voir `docs/security.md`, `docs/results.md`, `docs/notebook.md`

## Fonctionnalités implémentées

- **Hasher SHA-256** : Calcul de l'empreinte des fichiers PDF (backend/app/hashing.py)
- **Registre de diplômes** (DiplomaRegistry.sol) : Contrat minimal avec émission, lecture et révocation
- **Contrôle d'accès** : Uniquement l'émetteur peut émettre et révoquer (OpenZeppelin AccessControl)
- **API REST FastAPI** : Endpoints `/hash`, `/verify`, `/diplomas/{id}`
- **Interface Next.js** : Pages d'émission, vérification et révocation avec MetaMask
- **Tests unitaires** : 9 tests frontend, 44 tests backend (hors intégration) et 1 test d'intégration, 87 tests agents (agents Quorum, LLM simulé sans réseau, banc d'essai et notebook)
- **Agents de sécurité Quorum** : Attaquant, défenseur et contrôleur pour tester la résilience du réseau local (surveillance, alertes, actions simulées par défaut)
- **Agents LLM** : Attaquant (choix de scénario), défenseur (choix d'action) et contrôleur sélectionnable (`rules` ou `llm`), sans repli silencieux vers les règles
- **Banc d'essai** : Mode `dry_run` par défaut et mode `--execute` limité à une cible locale (`127.0.0.1` / `localhost`)
- **Notebook** : Sections hachage, règles de statut, API, performances, agents à règles et comparaison LLM vs règles, alimentées par des données versionnées dans `notebooks/data/`
- **Docker** : Conteneurs pour chain, backend et frontend avec `docker-compose.yml`
- **CI/CD** : GitHub Actions avec 4 jobs (contrats, backend, frontend, Docker)

### Source des chiffres
- Résultats d'exécution ; voir `docs/results.md`, `docs/llm-comparison.md`, `docs/notebook.md`

## Résultats

- Tous les 4 statuts de vérification fonctionnent : authentique, falsifié, révoqué, inconnu
- Détection à 100 % des falsifications (10/10)
- Aucun faux positif "authentique" sur 10 essais
- Temps de vérification moyen : ~0,48 s (réseau local)
- Gas consommé pour issueDiploma : ~154 000 gas (Hardhat, mesure antérieure) ; mesure sur Quorum (scénario e2e) : 74 593 gas en moyenne sur 5 émissions, 30 700 gas pour une révocation

### Source des chiffres
- Exécution locale ; voir `docs/results.md`. Les chiffres de la comparaison LLM sont dans `docs/llm-comparison.md` et `agents/data/benchmark/comparison_2026-12-26T12-11-01.json`.

## Comparaison avec les travaux existants

Tableau de comparaison entre DiplomaChain et les travaux vérifiés de `docs/related-work.md` :

| Travail | Approche | Stockage | Métriques comparables | Limites de comparaison |
|---|---|---|---|---|
| **Blockcerts** (standard ouvert) | Bibliothèques open source + ancrage blockchain | Hors chaîne, preuve on-chain | Architecture, interopérabilité, standard ouvert | Standard et outils sans métriques de performance publiées sur le guide consulté ; pas de contrat/backend déployé ici |
| **W3C VC Data Model v2.0** | Spécification de titres vérifiables (émetteur, détenteur, vérificateur) | Registre de données vérifiable | Modèle de données, sécurité, vie privée | Spécification normative sans mesures expérimentales |
| **EBSI** (Union européenne) | Infrastructure publique distribuée, registre et contrats intelligents | Infrastructure européenne | Cas d'usage diplômes transfrontaliers, architecture distribuée | Pas de métrique de performance publiée sur la page consultée ; échelle institutionnelle |
| **Revue systématique IEEE Access (2023)** | Revue de la littérature | Variable selon les systèmes étudiés | Cadre de comparaison, taxonomie | Article de synthèse, pas de banc d'essai reproductible dans notre environnement |
| **DIAR (2024)** | Système de génération et vérification de diplômes en couches | Architecture blockchain avec contrats intelligents | Approche de bout en bout, scénarios de test | Autre architecture et autre environnement ; valeurs non reprises |
| **Accredible** | Plateforme SaaS commerciale de titres numériques | Mixte propriétaire | Émission et vérification de titres | Solution propriétaire ; chiffres marketing non vérifiés indépendamment |

### Source des chiffres
- `docs/results.md` : mesures DiplomaChain ; `docs/llm-comparison.md` : agents LLM vs règles ; `docs/related-work.md` : références vérifiées et dates de consultation

## Agents LLM et comparaison

Description des agents implémentés et comparaison des résultats LLM vs règles sur les mêmes scénarios.

### Sous-section : Attaquant LLM

- Choix de scénario parmi 4 autorisés via LLM local (`llama3.1:8b`) : `RPC flood`, `spam de transactions invalides`, `émission non autorisée`, `isolement de pair`
- Le contexte du scénario testé est fourni au modèle ; une réponse hors liste lève une erreur comptée comme réponse invalide
- Réponses valides mesurées : 100,00 % sur les 20 runs du bench (4 scénarios × 5 runs)
- Accord avec le scénario cible des règles : 2 scénarios sur 4 (RPC flood et isolement de pair) ; le modèle choisit `RPC flood` pour le spam et `isolement de pair` pour l'émission non autorisée

### Sous-section : Défenseur LLM

- - Sélection d'une action de défense parmi `restart_node`, `enable_rate_limit`, `confirm_access_control`
- Réponses valides mesurées : 100,00 % sur les 20 runs
- Accord avec l'action attendue des règles : 3 cas sur 4 (75 %) ; le modèle choisit `restart_node` pour le RPC flood alors que les règles attendent `enable_rate_limit`, les autres actions correspondent

### Sous-section : Contrôleur

- Variante `rules` (comportement par défaut) ou variante `llm` sélectionnable via `build_graph(variant=...)`
- Non-régression du comportement par défaut vérifiée par les tests
- Aucun repli silencieux : une réponse LLM invalide lève une `ValueError` dans la variante `llm`

### Source des chiffres
- `docs/llm-comparison.md` : résultats de comparaison ; `agents/data/benchmark/comparison_2026-12-26T12-11-01.json` : sortie brute du banc d'essai ; tests dans `agents/tests/test_llm_agents.py` et `agents/tests/test_compare_llm.py`

## Description du travail

### Architecture

DiplomaChain sépare les responsabilités en couches indépendantes :

- **Contrat intelligent** (`contracts/`) : `DiplomaRegistry.sol` stocke les enregistrements `Diploma` (émetteur, empreinte, statut de révocation, horodatage) et applique le contrôle d'accès OpenZeppelin `AccessControl`. Aucune donnée personnelle ni fichier PDF n'est stocké on-chain.
- **Backend** (`backend/app/`) : service FastAPI exposant le calcul d'empreinte, la vérification de statut et la lecture d'un diplôme. La logique de hachage est isolée dans `hashing.py` ; la vérification combine l'état on-chain et le hash recalculé du fichier fourni.
- **Interface** (`frontend/`) : application Next.js avec connexion MetaMask pour l'émission et la révocation, et page de vérification grand public.
- **Agents** (`agents/`) : agents à règles pour les scénarios de sécurité, puis variante LLM locale (`agents/attacker/llm_agent.py`, `agents/defender/llm_agent.py`, `agents/graph/llm.py`, `agents/graph/build_graph.py`, `agents/graph/nodes_controller_llm.py`). Le client Ollama est paramétrable (modèle, URL locale, température) et les réponses sont parsées via un helper commun.
- **Outils d'évaluation** : `agents/benchmark/compare_llm.py` produit un JSON et un Markdown dans `agents/data/benchmark/` ; `agents/reporting/build_notebook.py` génère le notebook à partir de `notebooks/data/`.

### Implémentation

- **Hachage** : SHA-256 calculé sur les octets complets du fichier, sortie hexadécimale en minuscules ; documenté dans `docs/hashing.md`. Les vecteurs de test (`abc`, chaîne vide, `abc` modifié) sont rejoués dans le notebook.
- **Contrat** : émission réservée au rôle émetteur, lecture publique, révocation par l'émetteur ; les événements et règles de statut sont décrits dans `docs/security.md` et `docs/implementation-plan.md`.
- **API** : endpoints `/api/v1/hash`, `/api/v1/verify`, `/api/v1/diplomas/{diploma_id}` et `/health` (voir `docs/api.md`).
- **Agents** : le contrôleur `rules` renvoie une décision déterministe sans appel LLM ; le contrôleur `llm` interroge le défenseur puis l'attaquant, valide les sorties par rapport aux ensembles autorisés et propage les erreurs. Les prompts sont formulés comme un exercice de sécurité sur un réseau de test local, ce qui évite les refus de modèles locaux tout en conservant la tâche demandée.
- **Banc d'essai** : chaque scénario est exécuté avec les deux variantes sur le même contexte et le même ordre, avec `temperature=0` et 5 runs par variante et par scénario. Le mode `dry_run` utilise un stub local déterministe sans réseau ; le mode `--execute` refuse toute URL dont l'hôte n'est pas `127.0.0.1` ou `localhost`.

### Méthodes de test et de mesure

- **Tests backend** : pytest sur le hachage et l'API (`backend/tests/`), lint ruff.
- **Tests frontend** : lint et tests unitaires (`npm run lint`, `npm test`).
- **Tests agents** : pytest pour les agents Quorum (`agents/tests/test_*.py`) et pour les agents LLM avec un LLM simulé (`agents/tests/test_llm_agents.py`) : prompts, parsing, réponses invalides et contrôleur ; tests du garde local et du mode `dry_run` (`agents/tests/test_compare_llm.py`).
- **Tests notebook** : `agents/tests/test_notebook.py` vérifie la présence des données versionnées puis exécute le notebook en mémoire via `NotebookClient` (sans modifier le fichier) et contrôle l'absence d'erreur.
- **Mesures de performance** : scripts de benchmark locaux (`backend/scripts/`) sur nœud Hardhat ; résultats consignés dans `docs/results.md`.
- **Comparaison LLM** : métriques agrégées et par scénario (taux de succès, taux de réponses valides, itérations, durée, reproductibilité) calculées par `compare_llm.py` et copiées telles quelles dans `docs/llm-comparison.md` et `notebooks/data/llm_comparison.json`.

### Source des descriptions
- Code du dépôt : `contracts/`, `backend/`, `frontend/`, `agents/`, `notebooks/` ; documentation : `docs/hashing.md`, `docs/api.md`, `docs/security.md`, `docs/llm-comparison.md`, `docs/notebook.md`

## Résultats et comparaison

Présenter les résultats : mesures DiplomaChain (`docs/results.md`), agents à règles (`docs/security.md`), agents LLM et comparaison (`docs/llm-comparison.md`). Ajouter un tableau de comparaison avec les travaux de `docs/related-work.md`, en précisant ce qui est comparable et ce qui ne l'est pas (environnement, jeu de données, métriques). Les chiffres ci-dessous sont ceux du run réel du 2026-12-26, sans modification manuelle.

### Bilan des mesures DiplomaChain (locale, réseau Hardhat)

| Mesure | Valeur | Source |
|---|---|---|
| Statuts de vérification | 4 sur 4 fonctionnels | `docs/results.md` |
| Détection falsification | 100 % sur 10 essais | `docs/results.md` |
| Faux positifs "Authentique" | 0 sur 10 | `docs/results.md` |
| Temps vérification moyen | ~0,48 s (réseau local) | `docs/results.md` |
| Gas issueDiploma | ~154 000 gas | `docs/results.md` |

### Bilan de la comparaison LLM vs règles (cet ouvrage, run du 2026-12-26)

**Modèle** : `llama3.1:8b` (Ollama local, `temperature=0`)
**Runs** : 5 par variante et par scénario (4 scénarios)
**Machine** : DESKTOP-JL3JTKR (Windows-11-10.0.26300-SP0), Python 3.14.2
**Source brute** : `agents/data/benchmark/comparison_2026-12-26T12-11-01.json`

| Variante | Taux de succès | Taux réponses valides | Itérations moyennes | Durée moyenne (s) | Reproductibilité |
|---|---|---|---|---|---|
| Règles | 100.00% | 100.00% | 2.00 | 0.0000 | 100.00% |
| LLM (`llama3.1:8b`) | 25.00% | 100.00% | 2.00 | 9.1685 | 100.00% |

### Résultats par scénario (LLM vs règles)

| Scénario | Succès règles | Succès LLM | Réponses valides LLM | Durée moyenne LLM (s) | Reproductibilité LLM |
|---|---|---|---|---|---|
| RPC flood | 100.00% | 0.00% | 100.00% | 26.3025 | 100.00% |
| spam de transactions invalides | 100.00% | 0.00% | 100.00% | 2.6606 | 100.00% |
| émission non autorisée | 100.00% | 0.00% | 100.00% | 3.0811 | 100.00% |
| isolement de pair | 100.00% | 100.00% | 100.00% | 4.6296 | 100.00% |

### Interprétation

Sur cet échantillon, la variante LLM produit 100 % de réponses valides et reproductibles par scénario, mais son taux de succès n'est que de 25 % : elle ne retrouve la décision de référence des règles que pour l'isolement de pair. Elle choisit le bon scénario pour le RPC flood et l'isolement, mais confond le spam avec le RPC flood et l'émission non autorisée avec l'isolement de pair. Pour l'action, elle retrouve 3 décisions sur 4, en choisissant `restart_node` là où les règles attendent `enable_rate_limit` pour le RPC flood. La variante LLM est aussi beaucoup plus lente que les règles : environ 9,2 s par run en moyenne, contre quelques millisecondes pour les règles.

Ces résultats sont à interpréter avec prudence :

- **Petit échantillon** : 5 runs par scénario et variante (20 runs par variante au total).
- **Un seul modèle** : résultats dépendants de `llama3.1:8b` ; d'autres modèles ou tailles n'ont pas été testés.
- **Un seul poste** : durées non généralisables.
- **Scénarios simplifiés** : le banc d'essai compare uniquement deux décisions (scénario choisi, action de défense) sans exécuter les attaques ni les défenses réelles ; la décision de référence des règles est arbitraire et propre au banc d'essai.

### Source des chiffres
- `docs/llm-comparison.md` : résultats expérimentaux ; `docs/results.md` : mesures de base ; `agents/data/benchmark/comparison_2026-12-26T12-11-01.json` : sortie brute ; `notebooks/data/llm_comparison.json` : instantané lu par le notebook

## Limites et conclusion

### Limites

- **Environnement local** : les mesures de performance (~0,48 s pour `/verify`, ~154 000 gas) sont présentées pour un nœud Hardhat local ; les valeurs sur Sepolia ou un réseau public seraient différentes (latence, coût en gas réel).
- **Origine des mesures de base** : les temps et le gas repris de `docs/results.md` n'ont pas été re-mesurés dans cet incrément ; le script `backend/scripts/bench.py` contient encore des valeurs simulées et ne constitue pas un banc d'essai réel.
- **Un seul poste de travail** : toutes les mesures et la comparaison LLM proviennent d'une seule machine, ce qui limite leur généralisation.
- **Petit échantillon** : 10 diplômes authentiques et 10 falsifiés pour la détection ; 5 runs par scénario et par variante pour la comparaison LLM.
- **Modèle LLM local** : un seul modèle (`llama3.1:8b`) et un seul réglage (`temperature=0`). La reproductibilité observée (100 % par scénario sur 5 runs) ne garantit pas un comportement identique sur un autre matériel, une autre version du modèle ou avec une température non nulle.
- **Banc d'essai simplifié** : les scénarios sont des contextes textuels courts et les décisions attendues sont définies par des règles internes ; le banc n'exécute aucune attaque réelle sur le réseau.
- **Contrat non audité** : `DiplomaRegistry.sol` n'a fait l'objet d'aucun audit de sécurité externe ; il n'est pas déployé sur mainnet.
- **Pas de vérification d'identité** : DiplomaChain vérifie l'intégrité d'un fichier et son enregistrement par un émetteur autorisé, pas l'identité de la personne qui présente le diplôme.
- **Références tierces** : les chiffres commerciaux (Accredible) ne sont pas vérifiés indépendamment et les travaux académiques ne fournissent pas de métriques directement comparables à ce prototype.

### Conclusion

DiplomaChain répond aux objectifs fixés : les quatre statuts de vérification fonctionnent, les 10 falsifications générées sont détectées sans faux positif, et le coût de vérification reste faible sur réseau local (~0,48 s, ~154 000 gas pour l'émission sur Hardhat, 74 593 gas mesurés sur Quorum). Le notebook d'analyse de sécurité est exécutable hors ligne à partir de données versionnées (le notebook historique des runs Quorum a été retiré de la livraison), et le banc d'essai fournit des résultats reproductibles.

La comparaison LLM vs règles montre que, pour ces tâches simples et déterministes, les agents à règles restent plus fiables (100 % de succès) et beaucoup plus rapides que le modèle local (25 % de succès, ~9,2 s par run). Les agents LLM produisent néanmoins des réponses valides et reproductibles ; ils pourraient être utiles pour des contextes plus riches, à condition d'élargir l'évaluation.

### Pistes d'amélioration

- Élargir le banc d'essai : plus de runs, plusieurs modèles, contextes plus réalistes et décisions de référence validées indépendamment.
- Auditer le contrat intelligent et tester le déploiement sur Sepolia avec un coût en gas réel.
- Renforcer la vérification d'identité et la gestion des clés de l'émetteur.
- Ajouter des tests d'intégration de bout en bout entre frontend, backend et contrat.

### Source des chiffres
- Analyse propre au projet ; limites identifiées lors des tests et de la comparaison ; chiffres issus de `docs/results.md`, `docs/llm-comparison.md` et `agents/data/benchmark/comparison_2026-12-26T12-11-01.json`


---

# État de l'art - Systèmes de diplômes sur blockchain

Cette section répertorie les travaux existants sur les certificats académiques ou diplômes enregistrés sur une blockchain. Chaque entrée a été consultée le 24 décembre 2026 : seules les références dont le lien ou le DOI a été vérifié sont conservées. Les chiffres avancés par des sites commerciaux sont signalés comme non vérifiés indépendamment.

## 1. Blockcerts (standard ouvert)

- **Auteurs** : communauté open source Blockcerts ; conception initiale issue de prototypes du MIT Media Lab et de Learning Machine (aujourd'hui Hyland Credentials)
- **Année** : 2016 (lancement), standard maintenu depuis
- **Titre** : Blockcerts: The Open Standard for Blockchain Credentials
- **Lien ou DOI** : https://www.blockcerts.org/guide et https://www.blockcerts.org/about.html (pages officielles, consultées le 2026-12-24)
- **Approche** : standard ouvert et bibliothèques open source pour émettre et vérifier des titres officiels ancrés sur blockchain, y compris des diplômes académiques. Le guide met en avant un écosystème décentralisé centré sur le titulaire, l'usage de standards ouverts (identité auto-souveraine, portefeuille de certificats) et une compatibilité avec différentes blockchains.
- **Résultats mesurés** : le guide consulté ne publie pas de métriques de performance ou de taux de succès vérifiables ; il décrit l'architecture, les bibliothèques et les applications du standard.
- **Notes** : c'est l'une des références historiques du domaine. La comparaison directe avec DiplomaChain reste limitée : Blockcerts est une spécification et un ensemble d'outils, alors que DiplomaChain est un déploiement complet (contrat, backend, interface) évalué sur un réseau local.

## 2. W3C - Verifiable Credentials Data Model v2.0

- **Auteurs** : W3C Verifiable Credentials Working Group (éditeurs : M. Sporny, T. Thibodeau Jr, I. Herman, G. Cohen, M. B. Jones)
- **Année** : 2025 (Recommandation W3C du 15 mai 2025)
- **Titre** : Verifiable Credentials Data Model v2.0
- **Lien ou DOI** : https://www.w3.org/TR/vc-data-model-2.0/ (consulté le 2026-12-24)
- **Approche** : modèle de données extensible pour des attestations vérifiables de manière cryptographique, avec un écosystème à trois rôles (émetteur, détenteur, vérificateur) et un registre de données vérifiable. La spécification cite explicitement les certificats académiques comme cas d'usage et traite des considérations de sécurité, de vie privée et d'accessibilité.
- **Résultats mesurés** : spécification normative ; la page ne fournit pas de mesures expérimentales de performance.
- **Notes** : référence de standardisation pour la représentation des titres, là où DiplomaChain ne stocke qu'une empreinte SHA-256 et un statut de révocation dans un contrat Solidity minimal.

## 3. EBSI - European Blockchain Services Infrastructure

- **Auteurs** : Commission européenne / Europeum-EDIC (infrastructure publique européenne)
- **Année** : 2018-2026 (déclaration EBP en 2018, lancement de l'infrastructure et évolutions jusqu'en 2026)
- **Titre** : EBSI, infrastructure européenne de services blockchain pour les diplômes et données vérifiables
- **Lien ou DOI** : https://ec.europa.eu/digital-building-blocks/sites/spaces/EBSI/pages/590447955/What+is+EBSI (consulté le 2026-12-24)
- **Approche** : infrastructure publique distribuée entre institutions européennes, fondée sur un registre, des contrats intelligents et des services communs pour échanger et vérifier des données de confiance. Les diplômes constituent l'un des cas d'usage : un diplôme délivré dans un État membre peut être vérifié dans un autre sans système bilatéral dédié. La page indique des réseaux pilote, pré-production et production avec des nœuds opérés par des organisations indépendantes.
- **Résultats mesurés** : la page consultée présente l'architecture, l'historique et le nombre de nœuds par environnement ; aucune métrique de performance ni évaluation indépendante n'y est publiée.
- **Notes** : approche institutionnelle à l'échelle européenne, non comparable directement avec un prototype local à un seul émetteur.

## 4. Revue systématique de la littérature (Rustemi et al., 2023)

- **Auteurs** : A. Rustemi, F. Dalipi, V. Atanasovski, A. Risteski
- **Année** : 2023
- **Titre** : A Systematic Literature Review on Blockchain-Based Systems for Academic Certificate Verification
- **Lien ou DOI** : https://doi.org/10.1109/ACCESS.2023.3289598 (IEEE Access, vol. 11, p. 64679-64696 ; métadonnées vérifiées via Crossref, consulté le 2026-12-24)
- **Approche** : revue systématique des systèmes fondés sur blockchain pour la vérification des certificats académiques.
- **Résultats mesurés** : article de synthèse (97 références listées dans Crossref) ; il ne présente pas de mesure isolée comparable à notre banc d'essai.
- **Notes** : fournit le cadre de comparaison des architectures et des verrous du domaine. Nos mesures portent sur un seul déploiement local et ne prétendent pas généraliser ses conclusions.

## 5. DIAR (Rustemi et al., 2024)

- **Auteurs** : A. Rustemi, F. Dalipi, V. Atanasovski, A. Risteski
- **Année** : 2024
- **Titre** : DIAR: a blockchain-based system for generation and verification of academic diplomas
- **Lien ou DOI** : https://doi.org/10.1007/s42452-024-05984-1 (Discover Applied Sciences, vol. 6, article 297 ; métadonnées vérifiées via OpenAlex, consulté le 2026-12-24)
- **Approche** : système DIAR de génération et de vérification de diplômes académiques. L'article décrit un modèle conceptuel, une architecture en couches (génération, authentification des titres, interopérabilité), une analyse des contrats intelligents et une mise en œuvre testée sur des scénarios.
- **Résultats mesurés** : l'article est une proposition de système avec implémentation et scénarios de test ; ses valeurs ne sont pas reprises ici car elles portent sur un autre environnement et un autre jeu de données.
- **Notes** : travail le plus proche de notre objectif de bout en bout ; la comparaison chiffrée directe reste limitée par les différences d'architecture et d'environnement.

## 6. Accredible (plateforme commerciale)

- **Auteurs** : Accredible Ltd.
- **Année** : 2013-2026 (plateforme commerciale)
- **Titre** : Accredible - Digital Credential Platform
- **Lien ou DOI** : https://www.accredible.com/ (site officiel, consulté le 2026-12-24)
- **Approche** : plateforme SaaS pour créer, émettre, gérer et vérifier des certificats et badges numériques, avec des fonctions de surveillance de fraude et de partage. La page consultée ne présente pas de protocole blockchain ouvert.
- **Résultats mesurés** : le site affiche notamment « 212M+ » de titres numériques émis et vérifiés et « 2,300+ » clients. Ces chiffres sont des déclarations commerciales, non vérifiées indépendamment.
- **Notes** : solution propriétaire orientée produit ; la comparaison avec DiplomaChain est limitée aux fonctions (émission, vérification) et non aux performances.

---

**Règle de vérification** : une référence sans lien ou DOI vérifiable (consulté le 24 décembre 2026) est supprimée de ce document. Les références IEEE P2056.1, Deloitte Academy et le DOI 10.1000/xyz23 qui figuraient dans une version antérieure n'ont pas pu être vérifiées et ont été retirées.


---

# Protocole de comparaison LLM vs agents à règles

## Tâche de chaque agent

- **Attaquant** : choisir le scénario parmi les 4 autorisés (RPC flood, spam de transactions invalides, émission non autorisée, isolement de pair) et ses paramètres.
- **Défenseur** : choisir l'action parmi `restart_node`, `enable_rate_limit`.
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
- Mode `dry_run` par défaut (stub local déterministe, aucun appel réseau).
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


---

# Résultats de mesure

Ce fichier doit être rempli à partir de **vos** mesures. Aucune valeur n'est écrite à l'avance.

## Procédure

1. Lancez la stack : `docker compose down && docker compose up --build`.
2. Générez le jeu de test (une fois) : `cd backend && python scripts/generate_samples.py`.
3. Émettez les 10 diplômes authentiques du `backend/samples/manifest.json` sur la chaîne locale.
   Le script d'émission n'est pas encore inclus : utilisez l'interface `/issue` ou un script ethers.js.
4. Lancez le benchmark : `cd backend && python scripts/bench.py --api http://localhost:8000 --runs 10`.
5. Recopiez la sortie ci-dessous, en indiquant la date et la machine.

## Résultats mesurés

| Date | Machine | Durée moyenne /verify | Écart-type | Falsifications détectées | Faux « authentique » |
|---|---|---|---|---|---|
| à compléter | à compléter | | | | |

## Interprétation

À rédiger : ce que les chiffres signifient, et leurs limites (réseau local, un seul poste, jeu de test de 10 diplômes).
