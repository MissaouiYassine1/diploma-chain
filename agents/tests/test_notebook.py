"""Test that the security analysis notebook executes end to end."""

from __future__ import annotations

import subprocess
import sys

import pytest


NOTEBOOK_PATH = "notebooks/security_analysis.ipynb"


def _run_notebook(path: str = NOTEBOOK_PATH) -> subprocess.CompletedProcess:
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
            path,
        ],
        capture_output=True,
        text=True,
        cwd="D:\\projets\\diploma-chain",
    )


@pytest.mark.smoke
def test_notebook_executes_end_to_end():
    """Execute the notebook and verify no cell raises an error."""
    result = _run_notebook(NOTEBOOK_PATH)
    assert result.returncode == 0, (
        f"Notebook execution failed:\n"
        f"stdout: {result.stdout[-2000:]}\n"
        f"stderr: {result.stderr[-2000:]}"
    )


@pytest.mark.smoke
def test_notebook_has_cells():
    """Verify the notebook has the expected number of cells."""
    import nbformat

    with open(NOTEBOOK_PATH, encoding="utf-8") as f:
        nb = nbformat.read(f, as_version=4)

    assert len(nb.cells) > 0, "The notebook has no cells"
    # We expect at least the sections built by build_notebook.py
    assert len(nb.cells) >= 8, f"Expected at least 8 cells, got {len(nb.cells)}"
