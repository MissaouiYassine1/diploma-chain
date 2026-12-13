from __future__ import annotations

import json
import time
from typing import Optional, Dict, Any

from web3 import Web3
from web3.exceptions import (  # type: ignore[attr-defined]
    TimeoutRequest,
    ConnectionError as Web3ConnectionError,
    BlockNumberTooHigh,
)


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
    
    def get_diploma(self, diploma_id: str) -> Optional[DiplomaRecord]:
        """Récupère un diplôme depuis la blockchain par son identifiant.
        
        Args:
            diploma_id: Identifiant pseudonymisé du diplôme.
            
        Returns:
            DiplomaRecord si trouvé, None si inconnu.
        """
        raise NotImplementedError()


class Web3ChainReader(ChainReader):
    """Implémentation de ChainReader utilisant web3.py."""
    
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
        with open(abi_path, 'r') as f:
            abi = json.load(f)["abi"]
        
        # Initialiser web3
        self.w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": timeout}))
        
        # Vérifier la connexion
        if not self.w3.isConnected():
            raise ConnectionError(f"Impossible de se connecter au RPC: {rpc_url}")
        
        # Charger le contrat
        self.contract = self.w3.eth.contract(address=contract_address, abi=abi)
        
        # Calculer la clé de hachage pour le mapping du contrat
        self.diploma_key = Web3.keccak(text="DIP-2026-0001")
    
    def _call_with_retries(self, call_func, error_messages: list[str] = None) -> Any:
        """Effectue un appel de contrat avec nouvelles tentatives.
        
        Args:
            call_func: Fonction d'appel web3 à exécuter.
            error_messages: Liste de messages d'erreur à vérifier.
            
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
            except (TimeoutRequest, Web3ConnectionError) as e:
                last_error = e
                if attempt < self.retries:
                    time.sleep(1 * (attempt + 1))  # Délai exponentiel court
                continue
            except Exception as e:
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
    
    def get_diploma(self, diploma_id: str) -> Optional[DiplomaRecord]:
        """Récupère un diplôme depuis la blockchain.
        
        Args:
            diploma_id: Identifiant pseudonymisé du diplôme.
            
        Returns:
            DiplomaRecord si trouvé, None si inconnu ou en cas d'erreur.
        """
        try:
            key = self._get_diploma_key(diploma_id)
            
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
                # Le diplôme n'existe pas ou erreur blockchain - retourner None
                pass
            
            # Vérifier si le diplôme existe via la mapping directe
            try:
                exists_result = self._call_with_retries(
                    self.contract.functions.exists(diploma_id)
                )
                if not bool(exists_result):
                    return None  # Diplôme inconnu
            except Exception:
                pass
            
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
                return None
                
        except Exception as e:
            # En cas d'erreur critique (nœud inaccessible, etc.), lever
            raise
        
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