from __future__ import annotations

import json
import logging
import time
from typing import Any

from web3 import Web3

from backend.core.config import settings

logger = logging.getLogger(__name__)


class DiplomaRecord:
    """Représentation d'un diplôme lu depuis la blockchain."""
    def __init__(self, document_hash: str, issuer: str, issued_at: int, revoked: bool, exists: bool):
        self.document_hash = document_hash
        self.issuer = issuer
        self.issued_at = issued_at
        self.revoked = revoked
        self.exists = exists

    def __repr__(self) -> str:
        return f"DiplomaRecord(hash={self.document_hash[:10]}..., issuer={self.issuer}, " \
               f"issued_at={self.issued_at}, revoked={self.revoked}, exists={self.exists})"


class ChainReader:
    """Interface abstraite pour la lecture de la blockchain."""
    
    def get_diploma(self, diploma_id: str) -> DiplomaRecord | None:
        """Récupère un diplôme depuis la blockchain par son identifiant.
        
        Args:
            diploma_id: Identifiant pseudonymisé du diplôme.
            
        Returns:
            DiplomaRecord si trouvé, None si inconnu.
        """
        raise NotImplementedError()


class Web3ChainReader(ChainReader):
    """Implémentation de ChainReader utilisant web3.py (nécessite un nœud RPC)."""
    
    def __init__(
        self,
        rpc_url: str,
        contract_address: str,
        abi_path: str,
        timeout: int = 10,
        retries: int = 2,
    ):
        """Initialise le lecteur blockchain.
        
        Args:
            rpc_url: URL du nœud RPC (ex: http://127.0.0.1:8545 ou URL Sepolia).
            contract_address: Adresse du contrat DiplomaRegistry.
            abi_path: Chemin vers le fichier JSON de l'ABI.
            timeout: Timeout en secondes pour les appels RPC.
            retries: Nombre de nouvelles tentatives en cas d'échec.
        """
        self.rpc_url = rpc_url
        self.contract_address = contract_address
        self.timeout = timeout
        self.retries = retries
        
        # Charger l'ABI
        with open(abi_path, encoding="utf-8") as f:
            self.abi = json.load(f)["abi"]
        
        # Initialiser web3
        self.w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": timeout}))
        self.contract = (
            self.w3.eth.contract(
                address=self.w3.to_checksum_address(contract_address),
                abi=self.abi,
            )
            if contract_address
            else None
        )
        
        # Vérifier la connexion (ne pas lever d'erreur si pas de nœud)
        self._connected = self.w3.is_connected() if hasattr(self.w3, 'is_connected') else False
    
    def is_connected(self) -> bool:
        """Vérifie si le lecteur est connecté au nœud RPC."""
        return self._connected
    
    def _call_with_retries(self, call_func) -> Any:
        """Effectue un appel de contrat avec nouvelles tentatives.
        
        Args:
            call_func: Fonction d'appel web3 à exécuter.
            
        Returns:
            Résultat de l'appel.
            
        Raises:
            Exception: Si l'appel échoue après toutes les nouvelles tentatives.
        """
        last_error = None
        for attempt in range(self.retries + 1):
            try:
                result = call_func.call()
                return result
            except Exception as e:  # noqa: BLE001 - on retente puis on relance l'erreur
                last_error = e
                if attempt < self.retries:
                    time.sleep(1 * (attempt + 1))
                continue
        
        raise last_error or Exception("Appel de contrat échoué après nouvelles tentatives")
    
    def _get_diploma_key(self, diploma_id: str) -> bytes:
        """Calcule la clé de stockage keccak256 pour un identifiant de diplôme.
        
        Args:
            diploma_id: Identifiant pseudonymisé.
            
        Returns:
            Clé de 32 octets pour le mapping du contrat.
        """
        return Web3.keccak(text=diploma_id)
    
    def get_diploma(self, diploma_id: str) -> DiplomaRecord | None:
        """Récupère un diplôme depuis la blockchain.
        
        Args:
            diploma_id: Identifiant pseudonymisé du diplôme.
            
        Returns:
            DiplomaRecord si trouvé, None si inconnu ou en cas d'erreur.
        """
        # Si pas connecté ou contrat non configuré, retourner None
        if not self.is_connected() or self.contract is None:
            return None
        
        try:
            # Essayer d'appeler getDiploma du contrat
            try:
                result = self._call_with_retries(
                    self.contract.functions.getDiploma(diploma_id)
                )
                
                # Le résultat est un tuple (documentHash, issuer, issuedAt, revoked, exists)
                if isinstance(result, tuple) and len(result) == 5:
                    document_hash, issuer, issued_at, revoked, exists = result
                    return DiplomaRecord(
                        document_hash=self._to_hex(document_hash),
                        issuer=self._to_address(issuer),
                        issued_at=int(issued_at),
                        revoked=bool(revoked),
                        exists=bool(exists),
                    )
            except Exception:
                # Le diplôme n'existe pas ou erreur blockchain - continuer
                logger.debug("getDiploma indisponible pour %s", diploma_id, exc_info=True)
            
            # Vérifier si le diplôme existe via la mapping directe
            try:
                exists_result = self._call_with_retries(
                    self.contract.functions.exists(diploma_id)
                )
                if not bool(exists_result):
                    return None  # Diplôme inconnu
            except Exception:
                logger.debug("exists indisponible pour %s", diploma_id, exc_info=True)
            
            # Essayer d'obtenir les informations complètes
            try:
                result = self._call_with_retries(
                    self.contract.functions.getDiploma(diploma_id)
                )
                document_hash, issuer, issued_at, revoked, exists = result
                return DiplomaRecord(
                    document_hash=self._to_hex(document_hash),
                    issuer=self._to_address(issuer),
                    issued_at=int(issued_at),
                    revoked=bool(revoked),
                    exists=bool(exists),
                )
            except Exception:
                logger.debug("Lecture complète impossible pour %s", diploma_id, exc_info=True)
                return None
                
        except Exception:
            logger.debug("Erreur critique lors de la lecture de %s", diploma_id, exc_info=True)
            return None
    
    def _to_hex(self, value: Any) -> str:
        """Convertit une valeur en chaîne hexadécimale lowercase."""
        if isinstance(value, bytes):
            return value.hex()
        elif isinstance(value, int):
            return hex(value)
        elif isinstance(value, str):
            return value
        return str(value)
    
    def _to_address(self, value: Any) -> str:
        """Convertit une valeur en adresse Ethereum checksum."""
        if isinstance(value, str):
            return self.w3.to_checksum_address(value)
        return self.w3.to_checksum_address(int(value))


class FakeChainReader(ChainReader):
    """Faux lecteur blockchain pour les tests unitaires (sans réseau).
    
    Simule les réponses du contrat DiplomaRegistry sans avoir besoin
    d'un nœud RPC actif.
    """
    
    def __init__(
        self,
        fake_diplomas: dict[str, dict] | None = None,
    ):
        """Initialise le lecteur faux.
        
        Args:
            fake_diplomas: Dictionnaire mapping diploma_id -> dict avec
                les champs du diplôme. Si None, utilise des valeurs par défaut.
        """
        if fake_diplomas is None:
            # Diplômes de démonstration par défaut
            fake_diplomas = {
                "DIP-2026-0001": {
                    "document_hash": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
                    "issuer": "0xUniversity1",
                    "issued_at": 1700000000,
                    "revoked": False,
                    "exists": True,
                },
                "DIP-2026-REVOKED": {
                    "document_hash": "0xclone",
                    "issuer": "0xUniversity1",
                    "issued_at": 1700000000,
                    "revoked": True,
                    "exists": True,
                },
                "DIP-2026-0002": {
                    "document_hash": "0xdifferenthash",
                    "issuer": "0xUniversity2",
                    "issued_at": 1700000000,
                    "revoked": False,
                    "exists": True,
                },
            }
        self.fake_diplomas = fake_diplomas
    
    def get_diploma(self, diploma_id: str) -> DiplomaRecord | None:
        """Récupère un diplôme simulé (sans réseau).
        
        Args:
            diploma_id: Identifiant pseudonymisé du diplôme.
            
        Returns:
            DiplomaRecord simulé ou None si inconnu.
        """
        if diploma_id not in self.fake_diplomas:
            return None
        
        d = self.fake_diplomas[diploma_id]
        return DiplomaRecord(
            document_hash=d["document_hash"],
            issuer=d["issuer"],
            issued_at=d["issued_at"],
            revoked=d["revoked"],
            exists=d["exists"],
        )


def get_chain_reader(use_fake: bool = False) -> ChainReader:
    """Dépendance pour obtenir un lecteur blockchain.
    
    Args:
        use_fake: Si True, retourne un FakeChainReader pour les tests.
                 Si False, retourne un Web3ChainReader réel.
    
    Returns:
        Un objet ChainReader.
    """
    if use_fake:
        return FakeChainReader()
    
    return Web3ChainReader(
        rpc_url=settings.rpc_url,
        contract_address=settings.contract_address,
        abi_path="backend/app/abi/DiplomaRegistry.json",
        timeout=10,
        retries=2,
    )