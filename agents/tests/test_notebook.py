"""Test that the security analysis notebook executes end to end."""

from __future__ import annotations

from pathlib import Path

import nbformat
import pytest
from nbclient import NotebookClient

REPO_ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK_PATH = REPO_ROOT / "notebooks" / "security_analysis.ipynb"
DATA_DIR = REPO_ROOT / "notebooks" / "data"

DATA_FILES = (
    "hashing.json",
    "verification_rules.json",
    "benchmark_results.json",
    "agents_rules.json",
    "llm_comparison.json",
)


@pytest.mark.smoke
def test_notebook_donnees_versionnees():
    """All versioned data snapshots must exist."""
    for name in DATA_FILES:
        assert (DATA_DIR / name).is_file(), f"Missing data file: {name}"


@pytest.mark.smoke
def test_notebook_has_cells():
    """Verify the notebook has the expected number of cells."""
    with open(NOTEBOOK_PATH, encoding="utf-8") as f:
        nb = nbformat.read(f, as_version=4)

    assert len(nb.cells) > 0, "The notebook has no cells"
    assert len(nb.cells) >= 8, f"Expected at least 8 cells, got {len(nb.cells)}"


@pytest.mark.smoke
def test_notebook_executes_end_to_end():
    """Execute the notebook in memory and verify no cell raises an error."""
    with open(NOTEBOOK_PATH, encoding="utf-8") as f:
        nb = nbformat.read(f, as_version=4)

    client = NotebookClient(
        nb,
        timeout=120,
        kernel_name="python3",
        resources={"metadata": {"path": str(REPO_ROOT)}},
    )
    client.execute()

    code_cells = [cell for cell in nb.cells if cell.cell_type == "code"]
    errors = [
        output
        for cell in code_cells
        for output in cell.get("outputs", [])
        if output.get("output_type") == "error"
    ]
    assert not errors, f"Notebook produced error outputs: {errors}"
    assert any(cell.get("outputs") for cell in code_cells)
