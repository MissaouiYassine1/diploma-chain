#!/usr/bin/env bash
# Reproduit les jobs CI (backend, agents) dans un environnement vide et des venvs neufs.
# À lancer avant chaque push :  bash scripts/ci-local.sh
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
PY="${PYTHON:-python3}"

echo "== Encodage des fichiers"
"$PY" "$ROOT/scripts/check_text_files.py"

# Environnement vide : aucune variable locale ne peut masquer un échec de CI
run_clean() {
  env -i PATH="/usr/bin:/bin:/usr/local/bin" HOME="$WORK" "$@"
}

echo "== Backend (FastAPI)"
run_clean "$PY" -m venv "$WORK/backend"
(cd "$ROOT/backend" && run_clean "$WORK/backend/bin/pip" install -q -r requirements-dev.txt \
  && run_clean "$WORK/backend/bin/ruff" check . \
  && run_clean "$WORK/backend/bin/pytest" -m "not integration" -q)

echo "== Agents (tests unitaires, LLM mocké)"
run_clean "$PY" -m venv "$WORK/agents"
(cd "$ROOT/agents" && run_clean "$WORK/agents/bin/pip" install -q -r requirements.txt \
  && run_clean "$WORK/agents/bin/pytest" tests -q)

echo "CI locale : tous les contrôles passent."
