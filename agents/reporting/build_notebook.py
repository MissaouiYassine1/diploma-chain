"""Notebook generator for security analysis.

This module generates the `notebooks/security_analysis.ipynb` Jupyter notebook
covering the DiplomaChain project: hashing, contract status rules, API,
benchmark results, rule-based agents and the LLM vs rules comparison.

Every section reads versioned data from `notebooks/data/*.json`; the notebook
executes offline, without Docker and without Ollama.

Usage
-----
    python -m agents.reporting.build_notebook --execute

The notebook is written to `notebooks/security_analysis.ipynb`.
"""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf

DATA_DIR = "notebooks/data"
NOTEBOOK_PATH = "notebooks/security_analysis.ipynb"


# ---------------------------------------------------------------------------
# Notebook cell builders (using nbformat.v4 API)
# ---------------------------------------------------------------------------


def Markdown(source: str) -> nbf.NotebookNode:
    """Create a Markdown cell returning a NotebookNode."""
    return nbf.v4.new_markdown_cell(source)


def Code(source: str, tags: list | None = None) -> nbf.NotebookNode:
    """Create a Code cell returning a NotebookNode."""
    cell = nbf.v4.new_code_cell(source)
    if tags:
        cell["metadata"]["tags"] = tags
    return cell


# ---------------------------------------------------------------------------
# Notebook sections
# ---------------------------------------------------------------------------


def section_setup() -> list[nbf.NotebookNode]:
    """Section: locate repository root and versioned data directory."""
    return [
        Code(
            """from pathlib import Path

ROOT = Path.cwd()
while not (ROOT / "notebooks" / "data").exists() and ROOT != ROOT.parent:
    ROOT = ROOT.parent

DATA_DIR = ROOT / "notebooks" / "data"
assert DATA_DIR.exists(), f"Dossier de données introuvable : {DATA_DIR}"
print(f"Racine du dépôt : {ROOT}")
print(f"Données versionnées : {DATA_DIR}")"""
        )
    ]


def section_hashing() -> list[nbf.NotebookNode]:
    """Section: SHA-256 hashing known-answer checks."""
    return [
        Markdown(
            "## 1. Hachage SHA-256\n\n"
            "Vecteurs de test versionnés dans `notebooks/data/hashing.json`. "
            "Le hash est recalculé avec `hashlib` et comparé aux valeurs attendues."
        ),
        Code(
            """import hashlib
import json

import pandas as pd

hashing = json.loads((DATA_DIR / "hashing.json").read_text(encoding="utf-8"))
rows = []
for vector in hashing["vectors"]:
    computed = hashlib.sha256(vector["input"].encode("utf-8")).hexdigest()
    rows.append(
        {
            "vecteur": vector["label"],
            "sha256 attendu": vector["expected_sha256"],
            "sha256 calculé": computed,
            "identique": computed == vector["expected_sha256"],
        }
    )
hashing_df = pd.DataFrame(rows)
assert hashing_df["identique"].all(), "Un vecteur SHA-256 ne correspond pas"
assert rows[0]["sha256 attendu"] != rows[2]["sha256 attendu"]
hashing_df"""
        ),
    ]


def section_contract() -> list[nbf.NotebookNode]:
    """Section: registry rules and verification statuses."""
    return [
        Markdown(
            "## 2. Registre et contrôle d'accès\n\n"
            "Règles de statut appliquées par le backend, lues depuis "
            "`notebooks/data/verification_rules.json`."
        ),
        Code(
            """import json

import pandas as pd

verification = json.loads(
    (DATA_DIR / "verification_rules.json").read_text(encoding="utf-8")
)
statuses_df = pd.DataFrame(verification["statuses"])
statuses_df"""
        ),
    ]


def section_api() -> list[nbf.NotebookNode]:
    """Section: verification API endpoints."""
    return [
        Markdown(
            "## 3. API de vérification\n\n"
            "Endpoints exposés par le backend FastAPI (source : "
            "`notebooks/data/verification_rules.json`)."
        ),
        Code(
            """endpoints_df = pd.DataFrame(verification["endpoints"])
endpoints_df"""
        ),
    ]


def section_bench() -> list[nbf.NotebookNode]:
    """Section: performance and detection measurements."""
    return [
        Markdown(
            "## 4. Mesures de performance\n\n"
            "Chiffres issus de `docs/results.md` et versionnés dans "
            "`notebooks/data/benchmark_results.json`."
        ),
        Code(
            """import json

import pandas as pd

bench = json.loads(
    (DATA_DIR / "benchmark_results.json").read_text(encoding="utf-8")
)
detection = bench["detection"]
bench_rows = [
    {
        "mesure": "Gas issueDiploma (moyenne)",
        "valeur": f"{bench['gas']['mean']} gas",
    },
    {
        "mesure": "Durée /verify (moyenne, 10 essais)",
        "valeur": f"{bench['verify']['mean_seconds']:.2f} s",
    },
    {
        "mesure": "Durée /verify (écart-type)",
        "valeur": f"{bench['verify']['std_seconds']:.2f} s",
    },
    {
        "mesure": "Détection des falsifications",
        "valeur": f"{detection['forged_detected']}/{detection['forged_total']}",
    },
    {
        "mesure": "Diplômes authentiques détectés",
        "valeur": (
            f"{detection['authentic_detected']}/{detection['authentic_total']}"
        ),
    },
    {
        "mesure": "Faux positifs Authentique",
        "valeur": (
            f"{detection['false_positive_authentic']}/"
            f"{detection['authentic_total']}"
        ),
    },
]
assert detection["forged_detected"] == detection["forged_total"]
assert detection["false_positive_authentic"] == 0
bench_df = pd.DataFrame(bench_rows)
bench_df"""
        ),
    ]


def section_agents_rules() -> list[nbf.NotebookNode]:
    """Section: rule-based agents reference decisions."""
    return [
        Markdown(
            "## 5. Agents à règles\n\n"
            "Décisions de référence des règles pour chaque scénario "
            "(`notebooks/data/agents_rules.json`)."
        ),
        Code(
            """import json

import pandas as pd

agents_rules = json.loads(
    (DATA_DIR / "agents_rules.json").read_text(encoding="utf-8")
)
rules_table = pd.DataFrame(
    [
        {
            "scénario": scenario,
            "action de défense (règles)": agents_rules["rule_actions"][scenario],
        }
        for scenario in agents_rules["scenarios"]
    ]
)
rules_table"""
        ),
    ]


def section_llm_comparison() -> list[nbf.NotebookNode]:
    """Section: LLM vs rules comparison with tables and chart."""
    return [
        Markdown(
            "## 6. Agents LLM et comparaison\n\n"
            "Résultats du run réel (`--execute`) du banc d'essai LLM vs règles, "
            "versionnés dans `notebooks/data/llm_comparison.json`. "
            "Chaque run comporte deux décisions (attaquant puis défenseur), "
            "avec `temperature=0`."
        ),
        Code(
            """import json

import pandas as pd

comparison = json.loads(
    (DATA_DIR / "llm_comparison.json").read_text(encoding="utf-8")
)
print(f"Modèle : {comparison['model']}")
print(
    f"Mode : {comparison['mode']} | runs : {comparison['runs']} | "
    f"date UTC : {comparison['timestamp']}"
)
print(f"Machine : {comparison['host']} ({comparison['platform']})")

aggregate_df = pd.DataFrame(
    [
        {
            "variante": variant,
            "taux de succès": f"{stats['success_rate']:.2%}",
            "réponses valides": f"{stats['valid_response_rate']:.2%}",
            "itérations moyennes": stats["avg_iterations"],
            "durée moyenne (s)": stats["avg_duration_seconds"],
            "reproductibilité": f"{stats['reproducibility']:.2%}",
        }
        for variant in ("rules", "llm")
        for stats in [comparison["results"][variant]["aggregate"]]
    ]
)
per_scenario_df = pd.DataFrame(
    [
        {
            "variante": variant,
            "scénario": scenario,
            "succès": f"{stats['success_rate']:.2%}",
            "réponses valides": f"{stats['valid_response_rate']:.2%}",
            "durée moyenne (s)": stats["avg_duration_seconds"],
            "reproductibilité": f"{stats['reproducibility']:.2%}",
        }
        for variant in ("rules", "llm")
        for scenario, stats in comparison["results"][variant][
            "per_scenario"
        ].items()
    ]
)
aggregate_df"""
        ),
        Code(
            """per_scenario_df"""
        ),
        Code(
            """import matplotlib.pyplot as plt
import pandas as pd

scenarios = comparison["scenarios"]
success_df = pd.DataFrame(
    {
        "règles": [
            comparison["results"]["rules"]["per_scenario"][s]["success_rate"]
            for s in scenarios
        ],
        "LLM": [
            comparison["results"]["llm"]["per_scenario"][s]["success_rate"]
            for s in scenarios
        ],
    },
    index=scenarios,
)
duration_df = pd.DataFrame(
    {
        "règles": [
            comparison["results"]["rules"]["per_scenario"][s][
                "avg_duration_seconds"
            ]
            for s in scenarios
        ],
        "LLM": [
            comparison["results"]["llm"]["per_scenario"][s][
                "avg_duration_seconds"
            ]
            for s in scenarios
        ],
    },
    index=scenarios,
)

fig, axes = plt.subplots(1, 2, figsize=(13, 4))
success_df.plot(kind="bar", ylim=(0, 1.05), rot=15, ax=axes[0])
axes[0].set_title("Taux de succès par scénario")
axes[0].set_ylabel("Taux de succès")
duration_df.plot(kind="bar", rot=15, ax=axes[1])
axes[1].set_title("Durée moyenne par run et par scénario")
axes[1].set_ylabel("Secondes")
plt.tight_layout()
plt.show()"""
        ),
    ]


def section_sources() -> list[nbf.NotebookNode]:
    """Section: artifact inventory and regeneration commands."""
    return [
        Markdown(
            "## 7. Sources et reproductibilité\n\n"
            "Toutes les données du notebook sont versionnées dans "
            "`notebooks/data/` :\n\n"
            "- `hashing.json` : vecteurs SHA-256 (source `backend/app/hashing.py`) ;\n"
            "- `verification_rules.json` : règles de statut et endpoints ;\n"
            "- `benchmark_results.json` : mesures de `docs/results.md` ;\n"
            "- `agents_rules.json` : décisions de référence des règles ;\n"
            "- `llm_comparison.json` : sortie du banc d'essai "
            "`agents/benchmark/compare_llm.py`.\n\n"
            "Commandes :\n\n"
            "```bash\n"
            "python -m agents.reporting.build_notebook --execute\n"
            "python -m nbconvert --to notebook --execute --inplace "
            "notebooks/security_analysis.ipynb\n"
            "```"
        ),
    ]


# ---------------------------------------------------------------------------
# Notebook assembly
# ---------------------------------------------------------------------------


def build_notebook() -> nbf.NotebookNode:
    """Build the full notebook with all sections."""
    notebook = nbf.v4.new_notebook()

    notebook.cells.append(Markdown("# Analyse de sécurité DiplomaChain"))
    notebook.cells.append(
        Markdown(
            "Ce notebook présente l'analyse de sécurité du projet DiplomaChain : "
            "hachage SHA-256, registre et règles de vérification, API, mesures de "
            "performance, agents à règles et comparaison des agents LLM avec les "
            "règles. Il s'exécute hors ligne à partir de fichiers versionnés."
        )
    )

    for section_fn in (
        section_setup,
        section_hashing,
        section_contract,
        section_api,
        section_bench,
        section_agents_rules,
        section_llm_comparison,
        section_sources,
    ):
        notebook.cells.extend(section_fn())

    return notebook


def write_notebook(path: Path | str = NOTEBOOK_PATH) -> None:
    """Write the notebook to disk.

    Parameters
    ----------
    path : Path or str
        Output path for the notebook. Defaults to
        ``notebooks/security_analysis.ipynb``.
    """
    nb = build_notebook()
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main() -> None:
    """Point d'entrée CLI : `--execute` écrit le notebook."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Générer le notebook d'analyse de sécurité"
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Générer et écrire le notebook (par défaut : afficher le résumé)",
    )
    args = parser.parse_args()

    if args.execute:
        write_notebook()
        print(
            f"Notebook écrit dans {Path(NOTEBOOK_PATH).resolve()}"
        )
    else:
        nb = build_notebook()
        print(f"Nombre de cellules : {len(nb.cells)}")
        for i, cell in enumerate(nb.cells):
            preview = cell.source[:60].replace("\n", " ") if cell.source else ""
            print(f"  [{i}] {cell.cell_type}: {preview}...")


if __name__ == "__main__":
    main()
