"""Génère le notebook d'analyse avec toutes les données embarquées.

Le notebook contient, dans une cellule, l'intégralité des données des runs (journaux
d'événements, résumés) et du scénario de diplômes sur Quorum. Il est donc lisible et
rejouable sans accès au réseau.

Usage :
    python -m agents.reporting.build_notebook                 # génère notebooks/quorum_security_analysis.ipynb
    python -m agents.reporting.build_quorum_notebook --execute       # génère puis exécute (sorties incluses)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import nbformat as nbf

from agents.common.config import REPO_ROOT, data_dir
from agents.common.logging_utils import read_events

NOTEBOOK_PATH = REPO_ROOT / "notebooks" / "security_analysis.ipynb"


def collect_data(base: Path) -> dict:
    """Rassembler tous les runs et le rapport Quorum dans un seul dictionnaire."""
    runs = {}
    for run_dir in sorted((base / "runs").glob("*")):
        summary_file = run_dir / "summary.json"
        if not summary_file.exists():
            continue
        runs[run_dir.name] = {
            "summary": json.loads(summary_file.read_text(encoding="utf-8")),
            "events": read_events(run_dir / "events.jsonl"),
        }
    e2e_file = base / "quorum_e2e.json"
    e2e = json.loads(e2e_file.read_text(encoding="utf-8")) if e2e_file.exists() else None
    return {"runs": runs, "quorum_e2e": e2e}


DATA_CELL = """import json

# Toutes les données du projet : journaux d'événements des trois agents, résumés de run
# et scénario de diplômes exécuté sur le réseau Quorum (Besu IBFT2).
DATA = json.loads(__PAYLOAD__)
RUNS = DATA["runs"]
E2E = DATA["quorum_e2e"]
print("Runs :", list(RUNS))
print("Événements par run :", {k: len(v["events"]) for k, v in RUNS.items()})
"""

ANALYSIS_CELLS: list[tuple[str, str]] = [
    (
        "markdown",
        "## 1. Résumé des runs\n\n"
        "Un run = un passage du graphe LangGraph (contrôleur, attaquant, défenseur). "
        "`exec-quorum-live` attaque les vrais nœuds Quorum. Les deux `sim-*` sont simulés "
        "(dry_run) : le second retire un nœud du réseau pour déclencher une alerte.",
    ),
    (
        "code",
        """import pandas as pd
import matplotlib.pyplot as plt

summary_df = pd.DataFrame([r["summary"] for r in RUNS.values()])
cols = ["run_id", "mode", "iterations", "attacks", "attacks_successful", "defenses",
        "defenses_successful", "alerts_last_step", "events_logged", "duration_s", "success"]
summary_df[cols]""",
    ),
    (
        "markdown",
        "## 2. Agent 1 : attaques\n\nTaux de réussite par scénario. Pour `unauthorized_issue`, "
        "un succès nul est le bon résultat : le contrôle d'accès tient.",
    ),
    (
        "code",
        """rows = []
for run_id, r in RUNS.items():
    for e in r["events"]:
        if e["event_type"].startswith("attacker.scenario."):
            p = e["payload"]
            rows.append({"run_id": run_id, "scenario": e["event_type"].split(".")[-1],
                         "success": p["success"], "latency_s": p["latency"],
                         "network_calls": p["network_calls"], "error": p.get("error")})
attacks_df = pd.DataFrame(rows)
rate = attacks_df.groupby(["scenario", "run_id"])["success"].mean().unstack().fillna(0)
ax = rate.plot(kind="bar", figsize=(9, 4), ylim=(0, 1), title="Taux de réussite des attaques")
ax.set_ylabel("taux de succès")
plt.tight_layout(); plt.show()
attacks_df.groupby(["run_id", "scenario"]).agg(
    tentatives=("success", "size"), reussites=("success", "sum"), latence_moy_s=("latency_s", "mean")
).round(3)""",
    ),
    (
        "code",
        """ev = attacks_df[attacks_df["error"].notna()][["run_id", "scenario", "error"]]
ev.drop_duplicates("error")""",
    ),
    (
        "markdown",
        "## 3. Agent 2 : défenses\n\nLatence de détection : délai entre la fin de l'attaque et le début "
        "de la défense (0 quand la défense répond à une alerte de surveillance).",
    ),
    (
        "code",
        """def_rows = []
for run_id, r in RUNS.items():
    for e in r["events"]:
        if e["event_type"].startswith("defender.action."):
            p = e["payload"]
            def_rows.append({"run_id": run_id, "action": e["event_type"].split(".", 2)[-1],
                             "success": p["success"], "detection_latency_ms": p["detection_latency_ms"]})
defenses_df = pd.DataFrame(def_rows)
defenses_df.groupby(["run_id", "action"]).agg(
    actions=("success", "size"), reussies=("success", "sum"),
    latence_moy_ms=("detection_latency_ms", "mean")).round(1)""",
    ),
    (
        "markdown",
        "## 4. Agent 3 : surveillance et contrôle\n\nÉtat des nœuds à chaque passage et décisions de routage.",
    ),
    (
        "code",
        """met = []
for run_id, r in RUNS.items():
    for e in r["events"]:
        if e["event_type"] == "monitor.metrics":
            p = e["payload"]
            met.append({"run_id": run_id, "node": p["rpc_url"].rsplit(":", 1)[1],
                        "status": p["status"], "block": p["block_number"], "latency_ms": p["latency_ms"]})
met_df = pd.DataFrame(met)
print(met_df.groupby(["run_id", "node", "status"]).size().unstack(fill_value=0))
live = met_df[met_df["run_id"] == "exec-quorum-live"]
fig, ax = plt.subplots(figsize=(9, 3.5))
for node, g in live.groupby("node"):
    ax.plot(range(len(g)), g["latency_ms"], marker=".", label=f"port {node}")
ax.set_title("Latence RPC des nœuds Quorum pendant l'attaque réelle")
ax.set_xlabel("passage de surveillance"); ax.set_ylabel("ms"); ax.legend()
plt.tight_layout(); plt.show()""",
    ),
    (
        "code",
        """dec = []
for run_id, r in RUNS.items():
    for e in r["events"]:
        if e["event_type"] == "controller.decision":
            p = e["payload"]
            dec.append({"run_id": run_id, "step": p["step"], "next_actor": p["next_actor"],
                        "reason": p["reason"], "alerts": p["alerts"]})
dec_df = pd.DataFrame(dec)
display(dec_df.groupby(["run_id", "reason"]).size().rename("decisions").to_frame())
dec_df[dec_df["run_id"] == "sim-node-failure"].head(10)""",
    ),
    (
        "markdown",
        "## 5. Plateforme DiplomaChain sur Quorum\n\nÉmission, vérification, falsification, révocation et "
        "cas d'identifiant inconnu, sur le contrat `DiplomaRegistry` déployé sur le réseau Quorum.",
    ),
    (
        "code",
        """checks = pd.DataFrame(E2E["checks"])[["diploma_id", "status", "computed_hash", "verify_latency_ms"]]
checks["attendu"] = [E2E["expected"][d] if i != 4 else "falsifie" for i, d in enumerate(checks["diploma_id"])]
checks["conforme"] = checks["status"] == checks["attendu"]
print("Réseau :", E2E["network"]["rpc_url"], "| chaîne", E2E["network"]["chain_id"],
      "| contrat", E2E["network"]["contract_address"])
print("Tous les statuts conformes :", E2E["all_as_expected"])
checks""",
    ),
    (
        "code",
        """iss = pd.DataFrame(E2E["issuances"])[["diploma_id", "send_ms", "mined_ms"]]
iss = pd.concat([iss, pd.DataFrame([{"diploma_id": E2E["revocation"]["diploma_id"] + " (révocation)",
                                    "send_ms": E2E["revocation"]["send_ms"],
                                    "mined_ms": E2E["revocation"]["mined_ms"]}])], ignore_index=True)
ax = iss.set_index("diploma_id")["mined_ms"].plot(kind="bar", figsize=(9, 3.5),
                                                  title="Temps de minage des transactions (ms)")
plt.tight_layout(); plt.show()
print("Latence moyenne de vérification :", round(checks["verify_latency_ms"].mean(), 1), "ms")
iss""",
    ),
    (
        "markdown",
        "## 6. Conclusions et limites\n\n"
        "- **Attaques réelles** : les 4 scénarios échouent sur le réseau local (contrôle d'accès, validation des "
        "transactions, débit RPC). `unauthorized_issue` revert avec `AccessControlUnauthorizedAccount`.\n"
        "- **Défense** : la boucle complète (attaque → détection → défense) est démontrée en simulation. "
        "Les défenses réelles `restart_node` échouent ici car Docker n'est pas disponible dans l'environnement de génération.\n"
        "- **Limites** : `enable_rate_limit` n'est pas implémenté en mode réel ; `peer_isolation` réel dépend de Docker ; "
        "les tests s'exécutent sur un réseau local de 4 validateurs, sans charge soutenue.\n"
        "- **Reproduction** : voir la section suivante.",
    ),
    (
        "markdown",
        "## 7. Reproduire\n\n"
        "```bash\n"
        "./infra/quorum/run-local-nodes.sh start           # ou docker compose -f infra/quorum/docker-compose.quorum.yml up -d\n"
        "python -m agents.orchestrator --execute --max-iterations 12\n"
        "python backend/scripts/quorum_e2e.py --out agents/data/quorum_e2e.json\n"
        "python -m agents.reporting.build_quorum_notebook --execute\n"
        "```",
    ),
]


def build(output: Path = NOTEBOOK_PATH, execute: bool = False) -> Path:
    base = data_dir()
    payload = json.dumps(collect_data(base), ensure_ascii=False)
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    nb.cells.append(nbf.v4.new_markdown_cell(
        "# DiplomaChain : analyse de sécurité multi-agents sur Quorum\n\n"
        "Ce notebook regroupe toutes les données du projet (runs des agents attaquant, défenseur et "
        "contrôleur, scénario de diplômes sur Quorum) et leur analyse. Les données sont embarquées : "
        "le notebook se rejoue sans accès au réseau."
    ))
    nb.cells.append(nbf.v4.new_code_cell(DATA_CELL.replace("__PAYLOAD__", repr(payload))))
    for kind, source in ANALYSIS_CELLS:
        cell = nbf.v4.new_markdown_cell(source) if kind == "markdown" else nbf.v4.new_code_cell(source)
        nb.cells.append(cell)

    output.parent.mkdir(parents=True, exist_ok=True)
    if execute:
        from nbclient import NotebookClient

        client = NotebookClient(nb, timeout=300, kernel_name="python3", resources={"metadata": {"path": str(output.parent)}})
        client.execute()
    nbf.write(nb, output)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Générer le notebook d'analyse DiplomaChain")
    parser.add_argument("--execute", action="store_true", help="exécuter les cellules (sorties incluses)")
    parser.add_argument("--output", default=str(NOTEBOOK_PATH))
    args = parser.parse_args()
    print("Notebook écrit :", build(Path(args.output), execute=args.execute))


if __name__ == "__main__":
    main()
