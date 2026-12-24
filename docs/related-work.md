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
