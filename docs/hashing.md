# SHA-256 Hachage

## Règles

- **Algorithme** : SHA-256 (Secure Hash Algorithm 256 bits).
- **Format de sortie** : chaîne hexadécimale de 64 caractères, minuscules.
- **Portée** : le hash est calculé sur l'intégralité du fichier (tous les octets), depuis le début jusqu'à la fin.
- **Fichier PDF** : le type est vérifié à partir des octets magiques (`%PDF-` au début du fichier), et non à partir de l'extension ou de l'en-tête `Content-Type`.
- **Limites** : aucune limite de taille théorique ; en pratique, le backend impose une taille maximale de 10 Mo (voir `docs/api.md`).

## Rôle du sel

Un "sel" (salt) n'est **pas retenu** dans le projet. Le hash est calculé directement sur les octets du fichier sans ajout de sel. Cela garantit la compatibilité avec la vérification côté employeur qui reproduit le même hash sur le PDF original. L'ajout d'un sel futur est Possible mais non prévu dans la version 1.0.

## Vecteurs connus

| Entrée | SHA-256 |
|---|---|
| `b"abc"` | `ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad` |
| `b""` (chaîne vide) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

## Utilisation backend

Le module `backend.app.hashing` expose deux fonctions :

- `sha256_bytes(data: bytes) -> str` : pour les petites données en mémoire.
- `sha256_stream(stream: BinaryIO, chunk_size: int = 65536) -> tuple[str, int]` : pour les fichiers de grande taille, lecture par blocs de 64 Ko.