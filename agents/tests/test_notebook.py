"""Test that the security analysis notebook executes end to end."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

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


def _run_notebook(path: Path = NOTEBOOK_PATH) -> subprocess.CompletedProcess:
    """Run the notebook with nbconvert (no network, no Docker)."""
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "nbconvert",
            "--to",
            "notebook",
            "--execute",
            "--inplace",
            "--ExecutePreprocessor.timeout=120",
            str(path),
        ],
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
        check=False,
    )


@pytest.mark.smoke
def test_notebook_donnees_versionnees():
    """All versioned data snapshots must exist."""
    for name in DATA_FILES:
        assert (DATA_DIR / name).is_file(), f"Missing data file: {name}"


@pytest.mark.smoke
def test_notebook_has_cells():
    """Verify the notebook has the expected number of cells."""
    import nbformat

    with open(NOTEBOOK_PATH, encoding="utf-8") as f:
        nb = nbformat.read(f, as_version=4)

    assert len(nb.cells) > 0, "The notebook has no cells"
    assert len(nb.cells) >= 8, f"Expected at least 8 cells, got {len(nb.cells)}"


@pytest.mark.smoke
def test_notebook_executes_end_to_end():
    """Execute the notebook and verify no cell raises an error."""
    result = _run_notebook()
    assert result.returncode == 0, (
        f"Notebook execution failed:\n"
        f"stdout: {result.stdout[-2000:]}\n"
        f"stderr: {result.stderr[-2000:]}"
    )

    import nbformat

    with open(NOTEBOOK_PATH, encoding="utf-8") as f:
        nb = nbformat.read(f, as_version=4)

    code_cells = [cell for cell in nb.cells if cell.cell_type == "code"]
    errors = [
        output
        for cell in code_cells
        for output in cell.get("outputs", [])
        if output.get("output_type") == "error"
    ]
    assert not errors, f"Notebook produced error outputs: {errors}"
    assert any(cell.get("outputs") for cell in code_cells)
