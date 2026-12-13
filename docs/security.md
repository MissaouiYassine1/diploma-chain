# Sécurité et limites

## Modèle de menace

L'attaquant peut :

1. **Intercepter le PDF** en transit entre l'université et le backend
   - *Atténuation* : Le PDF n'est jamais stocké sur le serveur, il est traité en mémoire et détruit après le hashage. Le réseau doit utiliser HTTPS (TLS).

2. **Falsifier un hash** en calculant un PDF qui correspond à un hash cible
   - *Atténuation* : SHA-256 est considéré comme résistant aux collisions. La probabilité de trouver deux fichiers ayant le même hash est astronomiquement faible (2^(-128)). Le PDF n'est pas stocké sur la blockchain, seule l'empreinte y est publiée.

3. **Usurper l'identité d'une université** en essayant d'émettre un diplôme sans MetaMask
   - *Atténuation* : L'émission et la révocation nécessitent une signature MetaMask. Sans clé privée, aucune transaction n'est possible. Le contrat vérifie que l'émetteur est le titulaire de UNIVERSITY_ROLE.

4. **Révoquer un diplôme sans autorisation**
   - *Atténuation* : Uniquement l'émetteur original (vérifié via `msg.sender == issuer` dans le contrat) peut révoquer un diplôme. Le contrat rejette les tentatives des autres comptes.

5. **Accéder aux données personnelles** contenues dans le PDF
   - *Atténuation* : Le PDF n'est jamais envoyé à la blockchain. Seule l'empreinte SHA-256 est publiée. Les données personnelles restent sur le poste de l'université.

## Choix de conception

| Décision | Rationale |
|---|---|
| **Backend sans clé privée** | Évite tout risque d'utilisation malveillante de la clé privée sur le serveur. L'émission est signée par l'utilisateur via MetaMask dans son navigateur. |
| **Pas de PDF sur chaîne** | Respect de la vie privée (RGPD/ données personnelles). L'empreinte SHA-256 suffit à l'identification. |
| **Contrats OpenZeppelin AccessControl** | Bibliothèque auditée, standard pour la gestion des rôles sur Ethereum. |
| **Réseau Sepolia uniquement** | Pas de valeur réelle en jeu, pas de déploiement en mainnet. |
| **Identifiants pseudonymisés** | `keccak256(bytes(diplomaId))` masque l'identifiant tout en permettant la lookup. |

## Limites connues

1. **Calcul du hash côté serveur** : Le hash SHA-256 est calculé par le backend, pas par le navigateur de l'utilisateur. Cela introduit une confiance minimale en le backend (bien que le PDF soit supprimé après traitement).

2. **Contrat non audité** : Le contrat a été développé dans un délai limité et n'a fait l'objet d'aucune audit formisé. Des tests unitaires et de couverture sont en place, mais des défauts de sécurité peuvent exister.

3. **Pas de vérification d'identité** : Le contrat n'empêche pas qu'une université émette un diplôme au nom d'une autre université si elle possède les bonnes clés MetaMask. L'identité des émetteurs est externe au contrat.

4. **Dépendance au réseau Ethereum** : La vérification nécessite un accès à un nœud Ethereum (Sepolia ou local). Sans connexion, l'API retourne une erreur 503.

5. **Taille maximale de 10 Mo** : Limite artificielle pour des raisons de performance et de coût de gaz. Les diplômes de très gros fichiers ne peuvent pas être traités.

6. **Un seul émetteur par compte** : Le compte MetaMask connecté est à la fois l'université émettrice et la seule entité pouvant révoquer ses diplômes.

## Pistes d'amélioration

- **Calcul du hash côté navigateur** avec `crypto.subtle.sha256` : Éliminer la confiance envers le backend pour le calcul du hash.
- **Intégration de OpenZeppelin AccessControl** : Remplacer le contrôle de rôlemanuel par le modèle standard d'OpenZeppelin.
- **Réseau mainnet (futur)** : Avec des mécanismes de sécurité renforcés et audit du contrat.
- **Interface de gestion des clés** : Permettre à plusieurs comptes universitaires d'être enregistrés.
- **Horodatage interne** : Ajouter un service d'horodatage sur chaîne pour vérifier la date d'émission.
- **Revocation multi-signatures** : Permettre à plusieurs administrateurs de gérer les révocations.