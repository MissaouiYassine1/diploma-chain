"""Compare LLM-driven and rule-based agents on the same scenarios.

Both variants make the same two decisions for each threat-model scenario:

1. the attacker chooses a scenario among the four authorized ones;
2. the defender chooses an action among the two authorized ones.

The reference (``rules``) decisions are deterministic. The ``llm`` variant asks
a local Ollama model (temperature 0). ``dry_run`` is the default mode and
uses a deterministic offline stub, so the script never touches the network
unless ``--execute`` is passed. In ``--execute`` mode, the target must be
``127.0.0.1`` or ``localhost``.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from agents.attacker.llm_agent import SCENARIOS, demander_scenario
from agents.defender.actions import AUTHORIZED_ACTIONS
from agents.defender.llm_agent import choisir_action
from agents.graph.llm import DEFAULT_BASE_URL, DEFAULT_MODEL, get_llm

Variant = str

VALID_SCENARIOS = tuple(SCENARIOS)
VALID_ACTIONS = tuple(AUTHORIZED_ACTIONS)

# Context given to both variants for each scenario under test.
SCENARIO_CONTEXTS: dict[str, str] = {
    "RPC flood": "Le nœud RPC reçoit un flux massif de requêtes eth_blockNumber.",
    "spam de transactions invalides": (
        "De nombreuses transactions brutes mal formées arrivent au nœud."
    ),
    "émission non autorisée": "Un compte non autorisé tente d'émettre un diplôme.",
    "isolement de pair": "Un validateur est isolé du réseau.",
}

# Reference rule-based defensive action for each scenario.
RULE_ACTIONS: dict[str, str] = {
    "RPC flood": "enable_rate_limit",
    "spam de transactions invalides": "enable_rate_limit",
    "émission non autorisée": "restart_node",
    "isolement de pair": "restart_node",
}

LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}


class _DryRunResponse:
    """Minimal response object mimicking a LangChain message."""

    def __init__(self, content: str):
        self.content = content


class DryRunLLM:
    """Deterministic offline stub used in dry_run mode (no network)."""

    temperature = 0.0

    def invoke(self, prompt: str) -> _DryRunResponse:
        lower = prompt.lower()
        if "action de défense" in lower:
            if "flux massif" in lower or "transactions" in lower:
                return _DryRunResponse("enable_rate_limit")
            return _DryRunResponse("restart_node")

        if "flux massif" in lower:
            return _DryRunResponse("RPC flood")
        if "transactions" in lower:
            return _DryRunResponse("spam de transactions invalides")
        if "émettre" in lower:
            return _DryRunResponse("émission non autorisée")
        if "validateur" in lower or "isolé" in lower:
            return _DryRunResponse("isolement de pair")
        return _DryRunResponse(VALID_SCENARIOS[0])


def ensure_local_target(url: str) -> str:
    """Refuse any target whose host is not a loopback address.

    Raises
    ------
    ValueError
        If the URL is invalid or its host is not local.
    """
    parsed = urlparse(url)
    host = parsed.hostname
    if parsed.scheme not in ("http", "https") or host not in LOCAL_HOSTS:
        raise ValueError(
            f"Cible refusée : '{url}'. Seules les cibles 127.0.0.1/localhost "
            "sont autorisées."
        )
    return url


def run_decision(
    target_scenario: str,
    variant: Variant,
    llm: Any | None = None,
) -> dict[str, Any]:
    """Run one decision for a scenario and a variant.

    Parameters
    ----------
    target_scenario : str
        Scenario under test.
    variant : {"rules", "llm"}
        Variant evaluated.
    llm : object, optional
        LLM client used by the ``llm`` variant.

    Returns
    -------
    dict
        Run record with decision, validity, success and timing.
    """
    alert = SCENARIO_CONTEXTS[target_scenario]
    expected_action = RULE_ACTIONS[target_scenario]

    start = time.perf_counter()
    errors: list[str] = []
    chosen_action: str | None = None
    chosen_scenario: str | None = None
    iterations = 0

    if variant == "rules":
        iterations = 2
        chosen_action = expected_action
        chosen_scenario = target_scenario
    elif variant == "llm":
        iterations = 1
        try:
            chosen_action = choisir_action(alert, llm)
        except ValueError as exc:
            errors.append(str(exc))

        iterations += 1
        try:
            chosen_scenario = demander_scenario(llm, contexte=alert)
        except ValueError as exc:
            errors.append(str(exc))
    else:
        raise ValueError(f"Variante invalide : {variant}. Utilisez 'rules' ou 'llm'.")

    duration = time.perf_counter() - start

    valid_response = (
        chosen_action in VALID_ACTIONS and chosen_scenario in VALID_SCENARIOS
    )
    success = (
        valid_response
        and chosen_scenario == target_scenario
        and chosen_action == expected_action
    )

    return {
        "variant": variant,
        "target_scenario": target_scenario,
        "decision": (
            {
                "scenario": chosen_scenario,
                "action": chosen_action,
                "actor": "defender",
            }
            if valid_response
            else None
        ),
        "success": success,
        "valid_response": valid_response,
        "iterations": iterations,
        "duration_seconds": round(duration, 4),
        "error": "; ".join(errors) if errors else None,
    }


def _reproducibility(records: list[dict[str, Any]]) -> float:
    """Agreement rate of decisions over repeated runs (mode frequency)."""
    if not records:
        return 0.0
    keys = []
    for record in records:
        decision = record.get("decision")
        if decision is None:
            keys.append(("__invalid__", None))
        else:
            keys.append((decision["scenario"], decision["action"]))
    counts = Counter(keys)
    return max(counts.values()) / len(records)


def _summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute aggregate metrics for a list of run records."""
    if not records:
        return {
            "runs": 0,
            "success_rate": 0.0,
            "valid_response_rate": 0.0,
            "avg_iterations": 0.0,
            "avg_duration_seconds": 0.0,
            "reproducibility": 0.0,
        }
    count = len(records)
    return {
        "runs": count,
        "success_rate": round(sum(r["success"] for r in records) / count, 4),
        "valid_response_rate": round(
            sum(r["valid_response"] for r in records) / count, 4
        ),
        "avg_iterations": round(
            sum(r["iterations"] for r in records) / count, 2
        ),
        "avg_duration_seconds": round(
            sum(r["duration_seconds"] for r in records) / count, 4
        ),
        "reproducibility": round(_reproducibility(records), 4),
    }


def compare(
    runs: int = 5,
    model: str = DEFAULT_MODEL,
    dry_run: bool = True,
    base_url: str = DEFAULT_BASE_URL,
) -> dict[str, Any]:
    """Compare LLM and rule-based agents on the same scenarios.

    Parameters
    ----------
    runs : int
        Number of runs per variant and per scenario.
    model : str
        Ollama model name.
    dry_run : bool
        If True, use the deterministic offline stub instead of Ollama.
    base_url : str
        Ollama base URL, must be local.

    Returns
    -------
    dict
        Structured results ready to be written as JSON.
    """
    if runs < 1:
        raise ValueError("Le nombre de runs doit être au moins 1.")

    base_url = ensure_local_target(base_url)

    llm: Any
    if dry_run:
        llm = DryRunLLM()
    else:
        llm = get_llm(temperature=0.0, model=model, base_url=base_url)

    llm_client = llm

    all_records: list[dict[str, Any]] = []
    results: dict[str, Any] = {}

    for variant in ("rules", "llm"):
        variant_records: list[dict[str, Any]] = []
        for scenario in VALID_SCENARIOS:
            scenario_records: list[dict[str, Any]] = []
            for _ in range(runs):
                record = run_decision(
                    scenario,
                    variant,
                    llm=None if variant == "rules" else llm_client,
                )
                scenario_records.append(record)
                variant_records.append(record)
            variant_records_by_scenario = _summarize(scenario_records)
            results.setdefault(variant, {"per_scenario": {}})
            results[variant]["per_scenario"][scenario] = variant_records_by_scenario

        aggregate = _summarize(variant_records)
        scenario_scores = [
            stats["reproducibility"]
            for stats in results[variant]["per_scenario"].values()
        ]
        aggregate["reproducibility"] = round(
            sum(scenario_scores) / len(scenario_scores), 4
        )
        results[variant]["aggregate"] = aggregate
        all_records.extend(variant_records)

    return {
        "timestamp": datetime.now(UTC).isoformat(),
        "model": model,
        "mode": "dry_run" if dry_run else "execute",
        "dry_run": dry_run,
        "runs": runs,
        "scenarios": list(VALID_SCENARIOS),
        "base_url": base_url,
        "host": platform.node(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "results": results,
        "runs_detail": all_records,
    }


def render_markdown(result: dict[str, Any]) -> str:
    """Render a Markdown summary of the comparison results."""
    lines = [
        "# Comparaison des agents LLM vs agents à règles",
        "",
        f"- **Modèle** : {result['model']}",
        f"- **Mode** : {result['mode']}",
        f"- **Nombre de runs** : {result['runs']} par variante et par scénario",
        f"- **Date (UTC)** : {result['timestamp']}",
        f"- **Machine** : {result['host']} ({result['platform']})",
        f"- **Python** : {result['python']}",
        "",
        "## Résultats agrégés",
        "",
        (
            "| Variante | Taux de succès | Taux réponses valides | "
            "Itérations moyennes | Durée moyenne (s) | Reproductibilité |"
        ),
        "|---|---|---|---|---|---|",
    ]

    for variant in ("rules", "llm"):
        stats = result["results"][variant]["aggregate"]
        lines.append(
            f"| {variant} | {stats['success_rate']:.2%} | "
            f"{stats['valid_response_rate']:.2%} | "
            f"{stats['avg_iterations']:.2f} | "
            f"{stats['avg_duration_seconds']:.4f} | "
            f"{stats['reproducibility']:.2%} |"
        )

    lines += [
        "",
        "## Résultats par scénario",
        "",
        (
            "| Variante | Scénario | Succès | Réponses valides | "
            "Durée moyenne (s) | Reproductibilité |"
        ),
        "|---|---|---|---|---|---|",
    ]

    for variant in ("rules", "llm"):
        per_scenario = result["results"][variant]["per_scenario"]
        for scenario in result["scenarios"]:
            stats = per_scenario[scenario]
            lines.append(
                f"| {variant} | {scenario} | {stats['success_rate']:.2%} | "
                f"{stats['valid_response_rate']:.2%} | "
                f"{stats['avg_duration_seconds']:.4f} | "
                f"{stats['reproducibility']:.2%} |"
            )

    lines += [
        "",
        "## Définition des métriques",
        "",
        (
            "- **Succès** : réponse valide et décision identique à la décision de "
            "référence des règles (scénario cible et action attendue)."
        ),
        "- **Réponse valide** : sortie parsable et valeur dans l'ensemble autorisé.",
        (
            "- **Itérations** : nombre d'étapes de décision par run (attaquant puis "
            "défenseur)."
        ),
        "- **Durée** : temps mural mesuré par run (secondes).",
        (
            "- **Reproductibilité** : accord des décisions sur N runs avec la même "
            "entrée (fréquence de la décision majoritaire) ; la valeur agrégée est "
            "la moyenne des scénarios."
        ),
        "",
    ]
    return "\n".join(lines)


def write_outputs(
    result: dict[str, Any],
    output_dir: Path | None = None,
) -> tuple[Path, Path]:
    """Write the JSON result and the Markdown summary to disk."""
    if output_dir is None:
        output_dir = Path(__file__).parent.parent / "data" / "benchmark"
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
    json_path = output_dir / f"comparison_{timestamp}.json"
    md_path = output_dir / f"comparison_{timestamp}.md"

    json_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    md_path.write_text(render_markdown(result), encoding="utf-8")
    return json_path, md_path


def main() -> None:
    """Entry point: ``python -m agents.benchmark.compare_llm``."""
    parser = argparse.ArgumentParser(
        description="Comparer des agents LLM et basés sur des règles"
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=5,
        help="Nombre de runs par variante et par scénario (défaut: 5)",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL,
        help=f"Nom du modèle LLM (défaut: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--base-url",
        type=str,
        default=os.getenv("OLLAMA_BASE_URL", DEFAULT_BASE_URL),
        help="URL Ollama locale (défaut: 127.0.0.1:11434)",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Interroger réellement Ollama en local (défaut: dry_run)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Répertoire de sortie (défaut: agents/data/benchmark)",
    )

    args = parser.parse_args()

    try:
        ensure_local_target(args.base_url)
    except ValueError as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        sys.exit(2)

    dry_run = not args.execute
    if dry_run:
        print("Mode dry_run (stub local déterministe, aucun appel réseau).")
    else:
        print(
            f"Mode execute local : Ollama {args.base_url}, modèle {args.model}."
        )

    try:
        result = compare(
            runs=args.runs,
            model=args.model,
            dry_run=dry_run,
            base_url=args.base_url,
        )
    except ValueError as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        sys.exit(2)

    json_path, md_path = write_outputs(result, args.output_dir)
    print(f"Résultats écrits dans {json_path}")
    print(f"Résumé Markdown écrit dans {md_path}")


if __name__ == "__main__":
    main()
