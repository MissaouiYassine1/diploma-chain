from __future__ import annotations

from enum import Enum


class VerificationStatus(Enum):
    """Statut de vérification d'un diplôme."""
    AUTHENTIQUE = "authentique"
    FALSIFIE = "falsifié"
    REVOQUE = "révoqué"
    INCONNU = "inconnu"


def verify(record: object, computed_hash: str) -> VerificationStatus:
    """Détermine le statut de vérification d'un diplôme.
    
    Applique les règles de statut suivantes (ordre de priorité) :
    
    1. Si `record.exists == False` → **INCONNU** (diplôme jamais enregistré)
    2. Si `record.revoked == True` → **REVOQUÉ** (prioritaire sur le reste)
    3 Si le hash calculé ≠ hash stocké sur chaîne → **FALSIFIÉ**
    4. Sinon → **AUTHENTIQUE**
    
    Args:
        record: Objet DiplomaRecord contenant les informations de la blockchain.
        computed_hash: SHA-256 du PDF calculé par le backend.
    
    Returns:
        Statut de vérification enuméré.
    """
    # Règle 1 : diplôme inconnu
    if not record.exists:
        return VerificationStatus.INCONNU
    
    # Règle 2 : diplôme révoqué (prioritaire)
    if record.revoked:
        return VerificationStatus.REVOQUE
    
    # Règle 3 : hash différent = falsifié
    if record.document_hash != computed_hash:
        return VerificationStatus.FALSIFIE
    
    # Règle 4 : correspondance = authentique
    return VerificationStatus.AUTHENTIQUE