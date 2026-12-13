#!/usr/bin/env python3
"""Génère un jeu de test reproductible : 10 diplômes fictifs et 10 falsifications.

- Les PDF authentiques ont un contenu fixe (aucune date courante) : leur empreinte
  ne change pas d'une exécution à l'autre.
- Chaque falsification modifie un seul élément du PDF authentique correspondant.
- Le fichier manifest.json liste les empreintes attendues (utilisées par bench.py).

Les fichiers sont écrits dans backend/samples/ (ignoré par Git).
Usage : python scripts/generate_samples.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "samples"

# Modification appliquée à chaque falsification : (texte original, texte modifié)
TAMPERINGS = [
    ("Mention : Bien", "Mention : Très bien"),
    ("Mention : Bien", "Mention : Passable"),
    ("Année : 2026", "Année : 2025"),
    ("Université de Sousse", "Université de Tunis"),
    ("Filière : Informatique", "Filière : Droit"),
    ("Diplôme : Licence", "Diplôme : Master"),
    ("Mention : Bien", "Mention : bien"),
    ("Année : 2026", "Année : 2026 "),
    ("Filière : Informatique", "Filiere : Informatique"),
    ("Mention : Bien", "Mention : Assez bien"),
]


def authentic_pdf(index: int) -> bytes:
    """PDF fictif et déterministe, numéro i."""
    body = (
        f"Diplome fictif {index:04d}\n"
        f"Diplôme : Licence\n"
        f"Filière : Informatique\n"
        f"Nom : Étudiant {'A' if index % 2 else 'B'}\n"
        f"Mention : Bien\n"
        f"Année : 2026\n"
        f"Université de Sousse\n"
        f"Identifiant : {index:04d}\n"
    )
    content = f"%PDF-1.4\n% {body}%%EOF\n"
    return content.encode("utf-8")


def main() -> None:
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {"authentic": [], "falsified": []}

    for i in range(1, 11):
        diploma_id = f"DIP-2026-{i:04d}"
        pdf = authentic_pdf(i)
        (SAMPLES_DIR / f"{diploma_id}.pdf").write_bytes(pdf)
        manifest["authentic"].append({
            "diploma_id": diploma_id,
            "file": f"{diploma_id}.pdf",
            "sha256": hashlib.sha256(pdf).hexdigest(),
        })

    for i, (original, tampered) in enumerate(TAMPERINGS, start=1):
        source = manifest["authentic"][i - 1]
        pdf = (SAMPLES_DIR / source["file"]).read_bytes()
        if original.encode() not in pdf:
            raise SystemExit(f"Texte introuvable dans {source['file']} : {original!r}")
        falsified = pdf.replace(original.encode(), tampered.encode(), 1)
        name = f"FALS-{i:02d}.pdf"
        (SAMPLES_DIR / name).write_bytes(falsified)
        manifest["falsified"].append({
            "diploma_id": source["diploma_id"],  # même identifiant que l'original
            "file": name,
            "sha256": hashlib.sha256(falsified).hexdigest(),
            "original_sha256": source["sha256"],
        })

    (SAMPLES_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(manifest['authentic'])} PDF authentiques et {len(manifest['falsified'])} falsifications écrits dans {SAMPLES_DIR}")


if __name__ == "__main__":
    main()
