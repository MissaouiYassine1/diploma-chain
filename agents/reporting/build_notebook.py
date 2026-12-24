"""Notebook generator for security analysis.

This module generates the `notebooks/security_analysis.ipynb` Jupyter notebook
covering the full DiplomaChain project: hashing, contract, API, agents, and
benchmark results.

Usage
-----
    python -m agents.reporting.build_notebook --execute

The notebook is written to `notebooks/security_analysis.ipynb`.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import nbformat as nbf


# ---------------------------------------------------------------------------
# Helpers to read project artefacts
# ---------------------------------------------------------------------------

def _read(path: Path) -> str:
    """Read a text file, returning its content."""
    return path.read_text(encoding="utf-8")


def _load_json(path: Path) -> dict:
    """Load a JSON file."""
    return json.loads(_read(path))


# ---------------------------------------------------------------------------
# Notebook cell builders (using nbformat.v4 API)
# ---------------------------------------------------------------------------

def Markdown(source: str) -> nbf.NotebookNode:
    """Create a Markdown cell returning a NotebookNode."""
    return nbf.v4.new_markdown_cell(source)


def Code(source: str, tags: list | None = None) -> nbf.NotebookNode:
    """Create a Code cell returning a NotebookNode."""
    return nbf.v4.new_code_cell(source, tags)


# ---------------------------------------------------------------------------
# Notebook sections
# ---------------------------------------------------------------------------

def section_hashing() -> list[nbf.NotebookNode]:
    """Section: SHA-256 hashing."""
    path = Path("docs/hashing.md")
    if path.exists():
        source = f"## Hachage SHA-256\n\n{_read(path)}"
    else:
        source = "## Hachage SHA-256\n*(documentation non trouvée)*"
    return [Markdown(source)]


def section_contract() -> list[nbf.NotebookNode]:
    """Section: registre et contrôle d'accès."""
    path = Path("docs/contract.md")
    if path.exists():
        source = f"## Registre et contrôle d'accès\n\n{_read(path)}"
    else:
        source = "## Registre et contrôle d'accès\n*(documentation non trouvée)*"
    return [Markdown(source)]


def section_api() -> list[nbf.NotebookNode]:
    """Section: API de vérification."""
    path = Path("docs/api.md")
    if path.exists():
        source = f"## API de vérification\n\n{_read(path)}"
    else:
        source = "## API de vérification\n*(documentation non trouvée)*"
    return [Markdown(source)]


def section_bench() -> list[nbf.NotebookNode]:
    """Section: mesures de performance."""
    results_path = Path("docs/results.md")
    if results_path.exists():
        source = f"## Mesures de performance\n\n{_read(results_path)}"
    else:
        source = "## Mesures de performance\n*(documentation non trouvée)*"
    return [Markdown(source)]


def section_agents_rules() -> list[nbf.NotebookNode]:
    """Section: agents à règles."""
    path = Path("docs/security-agents.md")
    if path.exists():
        source = f"## Agents à règles\n\n{_read(path)}"
    else:
        source = "## Agents à règles\n*(documentation non trouvée)*"
    return [Markdown(source)]


def section_llm_comparison() -> list[nbf.NotebookNode]:
    """Section: agents LLM et comparaison."""
    path = Path("docs/llm-comparison.md")
    if path.exists():
        source = f"## Agents LLM et comparaison\n\n{_read(path)}"
    else:
        source = "## Agents LLM et comparaison\n*(documentation non trouvée)*"
    return [Markdown(source)]


def section_notebook_generator() -> list[nbf.NotebookNode]:
    """Section: générateur de notebook."""
    path = Path("agents/reporting/build_notebook.py")
    if path.exists():
        source = f"## Générateur de notebook\n\n```python\n{_read(path)}\n```"
    else:
        source = "## Générateur de notebook\n*(fichier non trouvé)*"
    return [Markdown(source)]


# ---------------------------------------------------------------------------
# Notebook assembly
# ---------------------------------------------------------------------------

def build_notebook() -> nbf.NotebookNode:
    """Build the full notebook with all sections."""
    notebook = nbf.v4.new_notebook()

    # Title cell
    notebook.cells.append(Markdown("# Analyse de sécurité DiplomaChain"))

    # Introduction
    notebook.cells.append(
        Markdown(
            "Ce notebook présente l'analyse de sécurité du projet DiplomaChain, "
            "de la génération de l'empreinte SHA-256 à la vérification sur chaîne "
            "en passant par les agents basés sur des règles et les agents LLM."
        )
    )

    # Add sections
    for section_fn in [
        section_hashing,
        section_contract,
        section_api,
        section_bench,
        section_agents_rules,
        section_llm_comparison,
        section_notebook_generator,
    ]:
        notebook.cells.extend(section_fn())

    return notebook


def write_notebook(path: Path | str = "notebooks/security_analysis.ipynb") -> None:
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
        print(f"Notebook écrit dans {Path('notebooks/security_analysis.ipynb').resolve()}")
    else:
        # Dry-run : montrer le nombre de cellules
        nb = build_notebook()
        print(f"Nombre de cellules : {len(nb.cells)}")
        for i, cell in enumerate(nb.cells):
            preview = cell.source[:60].replace("\n", " ") if cell.source else ""
            print(f"  [{i}] {cell.cell_type}: {preview}...")


if __name__ == "__main__":
    main()
