from __future__ import annotations

import os
from typing import Optional


class settings:
    """Configuration de l'application via variables d'environnement."""
    
    # Réseau
    network: str = "hardhat"
    rpc_url: str = os.environ.get("RPC_URL", "http://127.0.0.1:8545")
    network_chain_id: int = 31337
    
    # Contrat
    contract_address: str = os.environ.get("CONTRACT_ADDRESS", "")
    
    # Frontend
    api_url: str = os.environ.get("NEXT_PUBLIC_API_URL", "http://localhost:8000")
    chain_id: int = int(os.environ.get("NEXT_PUBLIC_CHAIN_ID", "31337"))
    contract_address_frontend: str = os.environ.get("NEXT_PUBLIC_CONTRACT_ADDRESS", "")
    
    # Paramètres
    max_upload_mb: int = int(os.environ.get("MAX_UPLOAD_MB", "10"))