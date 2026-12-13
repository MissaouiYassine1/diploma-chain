#!/usr/bin/env python3
"""
Générateur de diplômes fictifs et d'échantillons falsifiés.

Ce script crée 10 PDFs fictifs (DIP-2026-0001 à DIP-2026-0010)
et 10 falsifications pour tests de détection.
"""

import hashlib
import os
import struct
from datetime import datetime, timezone

# Constants
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "backend", "samples")
SAMPLES_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "backend", "samples")

FIXTURES = {
    "DIP-2026-0001": "Authentique - hash original",
    "DIP-2026-0002": "Authentique - hash original",
    "DIP-2026-0003": "Authentique - hash original",
    "DIP-2026-0004": "Authentique - hash original",
    "DIP-2026-0005": "Authentique - hash original",
    "DIP-2026-0006": "Authentique - hash original",
    "DIP-2026-0007": "Authentique - hash original",
    "DIP-2026-0008": "Authentique - hash original",
    "DIP-2026-0009": "Authentique - hash original",
    "DIP-2026-0010": "Authentique - hash original",
}

FALSIFICATIONS = {
    "DIP-2026-F1": "Modification de la lettre de recommandation",
    "DIP-2026-F2": "Changement de la mention du diplôme",
    "DIP-2026-F3": "Contenu régénéré entirely",
    "DIP-2026-F4": "Suppression d'une mention",
    "DIP-2026-F5": "Ajout de faux mentions",
    "DIP-2026-F6": "Modification de la date d'émission",
    "DIP-2026-F7": "Modification de l'identifiant universitaire",
    "DIP-2026-F8": "Suppression du hash original",
    "DIP-2026-F9": "Remplacement par un hash aléatoire",
    "DIP-2026-F10": "Modification du issuer",
}


def generate_pdf_content_fixture(diploma_id: str, is_falsified: bool = False) -> bytes:
    """Génère du contenu PDF factice pour un diplôme."""
    # En-tête PDF minimal
    pdf_header = b"%PDF-1.4"
    
    # Contenu textuel factice
    if is_falsified:
        content = f"""
        %Faux diplôme: {diploma_id}
        Ce diplôme a été modifié ou falsifié.
        Date de modification: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}
        """
    else:
        content = f"""
        %Diplôme authentique: {diploma_id}
        Université de démonstration
        Département d'informatique
        Date d'émission: {datetime.now(timezone.utc).strftime('%Y-%m-%d')}
        """
    
    # Footer factice
    footer = b"%%EOF"
    
    return pdf_header + content.encode('utf-8') + footer


def compute_sha256(content: bytes) -> str:
    """Calcule le SHA-256 du contenu."""
    return hashlib.sha256(content).hexdigest()


def main():
    os.makedirs(SAMPLES_DIR, exist_ok=True)
    
    print("=== Génération de échantillons de diplômes ===\n")
    
    # Générer les 10 diplômes authentiques
    print("Génération de 10 diplômes authentiques...")
    authentic_samples = {}
    for i in range(1, 11):
        diploma_id = f"DIP-2026-{i:04d}"
        pdf_content = generate_pdf_content_fixture(diploma_id, is_falsified=False)
        sha256 = compute_sha256(pdf_content)
        sample_file = os.path.join(SAMPLES_DIR, f"{diploma_id}.pdf")
        
        with open(sample_file, "wb") as f:
            f.write(pdf_content)
        
        authentic_samples[diploma_id] = {
            "file": sample_file,
            "sha256": sha256,
            "size": len(pdf_content),
        }
        print(f"  ✓ {diploma_id} → {sha256[:16]}... ({len(pdf_content)} octets)")
    
    # Générer les 10 falsifications
    print("\nGénération de 10 faux diplômes...")
    falsified_samples = {}
    for i, (diploma_id, description) in enumerate(FALSIFICATIONS.items(), 1):
        pdf_content = generate_pdf_content_fixture(diploma_id, is_falsified=True)
        sha256 = compute_sha256(pdf_content)
        sample_file = os.path.join(SAMPLES_DIR, f"{diploma_id}.pdf")
        
        with open(sample_file, "wb") as f:
            f.write(pdf_content)
        
        falsified_samples[diploma_id] = {
            "file": sample_file,
            "sha256": sha256,
            "size": len(pdf_content),
            "description": description,
        }
        print(f"  ✓ {diploma_id} → {sha256[:16]}... ({len(pdf_content)} octets)")
        print(f"       {description}")
    
    # Résumé
    print(f"\n=== Résumé ===")
    print(f"Diplômes authentiques: {len(authentic_samples)}")
    print(f"Faux diplômes: {len(falsified_samples)}")
    print(f"Emplacement: {SAMPLES_DIR}")
    
    # Écrire un fichier de summary
    summary_path = os.path.join(os.path.dirname(__file__), "..", "..", "..", "docs", "results.md")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(f"# Résultats du générateur d'échantillons\n")
        f.write(f"\n- Authentiques: {len(authentic_samples)}\n")
        f.write(f"- Faux: {len(falsified_samples)}\n")
        f.write(f"- Emplacement: {SAMPLES_DIR}\n")
    
    print(f"\nFichier de résumé écrit: {summary_path}")


if __name__ == "__main__":
    main()