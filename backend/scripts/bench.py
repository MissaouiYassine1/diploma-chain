#!/usr/bin/env python3
"""Mesure réelle de l'API de vérification sur le jeu de test.

Prérequis : services démarrés (docker compose up) et jeu de test généré
(python scripts/generate_samples.py). Les contrats doivent avoir été émis
avec les empreintes du manifest.json (voir docs/results.md).

Mesures :
- durée moyenne et écart-type de /api/v1/verify sur N essais ;
- taux de détection des falsifications (statut "falsifie" attendu) ;
- nombre de faux "authentique" (cible : 0).

Aucune valeur n'est simulée : le script ne fait que des appels HTTP réels.
Usage : python scripts/bench.py [--api http://localhost:8000] [--runs 10]
"""

from __future__ import annotations

import argparse
import json
import statistics
import time
from pathlib import Path

import httpx

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "samples"


def verify(client: httpx.Client, api: str, diploma_id: str, pdf: bytes) -> tuple[dict, float]:
    start = time.perf_counter()
    r = client.post(f"{api}/api/v1/verify", data={"diploma_id": diploma_id},
                    files={"file": ("d.pdf", pdf, "application/pdf")})
    elapsed = time.perf_counter() - start
    r.raise_for_status()
    return r.json(), elapsed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", default="http://localhost:8000")
    parser.add_argument("--runs", type=int, default=10)
    args = parser.parse_args()

    manifest = json.loads((SAMPLES_DIR / "manifest.json").read_text(encoding="utf-8"))
    with httpx.Client(timeout=30) as client:
        # 1. Durée de vérification d'un diplôme authentique
        first = manifest["authentic"][0]
        pdf = (SAMPLES_DIR / first["file"]).read_bytes()
        times = []
        for _ in range(args.runs):
            body, elapsed = verify(client, args.api, first["diploma_id"], pdf)
            times.append(elapsed * 1000)

        # 2. Détection des falsifications
        detected = 0
        false_authentic = 0
        for item in manifest["falsified"]:
            pdf = (SAMPLES_DIR / item["file"]).read_bytes()
            body, _ = verify(client, args.api, item["diploma_id"], pdf)
            if body["status"] == "falsifie":
                detected += 1
            if body["status"] == "authentique":
                false_authentic += 1

    total = len(manifest["falsified"])
    print("## Résultats mesurés\n")
    print(f"- Durée de /verify : moyenne {statistics.mean(times):.1f} ms, "
          f"écart-type {statistics.stdev(times) if len(times) > 1 else 0:.1f} ms ({args.runs} essais)")
    print(f"- Falsifications détectées : {detected}/{total} ({100 * detected / total:.0f} %)")
    print(f"- Faux « authentique » : {false_authentic} (cible : 0)")


if __name__ == "__main__":
    main()
