"""Compare les agents LLM et les agents à règles sur les mêmes attaques.

Pour chaque run et chaque scénario du modèle de menaces, une même attaque est exécutée
(simulée en dry_run, réelle sur 127.0.0.1 avec --attack-execute). Les deux variantes sont
ensuite évaluées sur cette attaque :

- ``rules`` : la décision de référence est celle du vrai agent défenseur
  (``agents.defender.agent.rule_decision``), la même fonction que le graphe exécute ;
- ``llm``   : un LLM choisit le scénario (attaquant, à partir du contexte) puis l'action
  (défenseur, à partir de l'alerte réelle produite par l'attaque).

Un run est un succès si la variante choisit le scénario attendu ET l'action de référence.

Mode dry_run (défaut) : attaques simulées et LLM substitut hors ligne (``DryRunLLM``), donc aucun
appel réseau. Il valide le harnais, pas la qualité d'un LLM. Les mesures LLM réelles demandent
``--execute`` (Ollama local). L'attaque réelle est un choix séparé (``--attack-execute``).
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

from agents.attacker.agent import attack_entry, run_scenario
from agents.attacker.llm_agent import (
    PRIMITIVE_BY_SCENARIO,
    SCENARIO_CONTEXTS,
    SCENARIOS,
    demander_scenario,
)
from agents.defender.actions import AUTHORIZED_ACTIONS
from agents.defender.agent import rule_decision
from agents.defender.llm_agent import choisir_action
from agents.graph.llm import DEFAULT_BASE_URL, DEFAULT_MODEL, DryRunLLM, get_llm
from agents.graph.nodes_llm import alert_text

Variant = str

VALID_SCENARIOS = tuple(SCENARIOS)
VALID_ACTIONS = tuple(AUTHORIZED_ACTIONS)
DEFAULT_TARGET = "http://127.0.0.1:20000"

LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}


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


def run_attack(label: str, target: str, execute: bool) -> dict[str, Any]:
    """Exécuter l'attaque d'un scénario (une fois, partagée entre les deux variantes)."""
    primitive = PRIMITIVE_BY_SCENARIO[label]
    result = run_scenario(primitive, target, execute)
    return attack_entry(0, primitive, target, execute, result, decided_by="benchmark")


def run_decision(
    label: str,
    variant: Variant,
    attack: dict[str, Any],
    llm: Any | None = None,
) -> dict[str, Any]:
    """Évaluer une variante sur l'attaque déjà exécutée pour ce scénario.

    Parameters
    ----------
    label : str
        Scénario sous test (libellé LLM).
    variant : {"rules", "llm"}
        Variante évaluée.
    attack : dict
        Entrée d'historique de l'attaque réellement exécutée (même pour les deux variantes).
    llm : object, optional
        Client LLM, utilisé seulement par la variante ``llm``.
    """
    if variant not in ("rules", "llm"):
        raise ValueError(f"Variante invalide : {variant}. Utilisez 'rules' ou 'llm'.")

    # Référence : la décision du vrai agent défenseur sur cette attaque (rien n'est exécuté).
    _, expected_action = rule_decision([], attack)

    start = time.perf_counter()
    errors: list[str] = []
    chosen_action: str | None = None
    chosen_scenario: str | None = None
    iterations = 0

    if variant == "rules":
        # Les règles exécutent le scénario prévu par le plan, puis décident sur son résultat.
        iterations = 2
        chosen_scenario = label
        chosen_action = expected_action
    else:
        iterations = 1
        try:
            chosen_scenario = demander_scenario(llm, contexte=SCENARIO_CONTEXTS[label])
        except ValueError as exc:
            errors.append(str(exc))
        iterations += 1
        try:
            chosen_action = choisir_action(alert_text([], attack), llm)
        except ValueError as exc:
            errors.append(str(exc))

    duration = time.perf_counter() - start

    valid_response = chosen_action in VALID_ACTIONS and chosen_scenario in VALID_SCENARIOS
    success = (
        valid_response
        and chosen_scenario == label
        and chosen_action == expected_action
    )

    return {
        "variant": variant,
        "target_scenario": label,
        "attack": {
            "scenario": attack["scenario"],
            "success": attack["success"],
            "mode": attack["mode"],
        },
        "reference_action": expected_action,
        "decision": (
            {"scenario": chosen_scenario, "action": chosen_action, "actor": "defender"}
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
        "valid_response_rate": round(sum(r["valid_response"] for r in records) / count, 4),
        "avg_iterations": round(sum(r["iterations"] for r in records) / count, 2),
        "avg_duration_seconds": round(sum(r["duration_seconds"] for r in records) / count, 4),
        "reproducibility": round(_reproducibility(records), 4),
    }


def compare(
    runs: int = 5,
    model: str = DEFAULT_MODEL,
    dry_run: bool = True,
    base_url: str = DEFAULT_BASE_URL,
    attack_execute: bool = False,
    target: str = DEFAULT_TARGET,
) -> dict[str, Any]:
    """Compare LLM and rule-based agents on the same attacks.

    Parameters
    ----------
    runs : int
        Number of runs per scenario. Each run executes one attack per scenario, shared by both variants.
    model : str
        Ollama model name.
    dry_run : bool
        If True, use the offline stub instead of Ollama.
    base_url : str
        Ollama base URL, must be local.
    attack_execute : bool
        If True, the attacks are real (local targets only). Otherwise they are simulated.
    target : str
        Local RPC node that receives the attacks.

    Returns
    -------
    dict
        Structured results ready to be written as JSON.
    """
    if runs < 1:
        raise ValueError("Le nombre de runs doit être au moins 1.")

    base_url = ensure_local_target(base_url)
    target = ensure_local_target(target)

    llm: Any = DryRunLLM() if dry_run else get_llm(temperature=0.0, model=model, base_url=base_url)

    all_records: list[dict[str, Any]] = []
    per_variant: dict[str, dict[str, list[dict[str, Any]]]] = {"rules": {}, "llm": {}}

    for _ in range(runs):
        for label in VALID_SCENARIOS:
            # Une attaque par scénario et par run, partagée par les deux variantes.
            attack = run_attack(label, target, execute=attack_execute)
            for variant in ("rules", "llm"):
                record = run_decision(label, variant, attack, llm=llm if variant == "llm" else None)
                per_variant[variant].setdefault(label, []).append(record)
                all_records.append(record)

    results: dict[str, Any] = {}
    for variant in ("rules", "llm"):
        per_scenario = {label: _summarize(per_variant[variant][label]) for label in VALID_SCENARIOS}
        scenario_scores = [stats["reproducibility"] for stats in per_scenario.values()]
        variant_records = [r for label in VALID_SCENARIOS for r in per_variant[variant][label]]
        aggregate = _summarize(variant_records)
        aggregate["reproducibility"] = round(sum(scenario_scores) / len(scenario_scores), 4)
        results[variant] = {"per_scenario": per_scenario, "aggregate": aggregate}

    return {
        "timestamp": datetime.now(UTC).isoformat(),
        "model": model,
        "mode": "dry_run" if dry_run else "execute",
        "dry_run": dry_run,
        "attack_mode": "execute" if attack_execute else "dry_run",
        "runs": runs,
        "scenarios": list(VALID_SCENARIOS),
        "base_url": base_url,
        "target": target,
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
        f"- **Mode LLM** : {result['mode']}",
        f"- **Attaques** : {result.get('attack_mode', 'dry_run')} (cible {result.get('target', '')})",
        f"- **Nombre de runs** : {result['runs']} par scénario (une attaque partagée par variante)",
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
            "- **Succès** : réponse valide, scénario attendu et action identique à la référence "
            "(décision de `rule_decision`, le vrai agent défenseur, sur la même attaque)."
        ),
        "- **Réponse valide** : sortie parsable et valeur dans l'ensemble autorisé.",
        (
            "- **Itérations** : nombre d'étapes de décision par run (attaquant puis "
            "défenseur ; 2 pour les règles)."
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
        description="Comparer des agents LLM et basés sur des règles sur les mêmes attaques"
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=5,
        help="Nombre de runs par scénario (défaut: 5)",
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
        "--attack-execute",
        action="store_true",
        help="Exécuter de vraies attaques sur la cible locale (défaut: attaques simulées)",
    )
    parser.add_argument(
        "--target",
        type=str,
        default=DEFAULT_TARGET,
        help="Nœud RPC local visé par les attaques (défaut: 127.0.0.1:20000)",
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
        ensure_local_target(args.target)
    except ValueError as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        sys.exit(2)

    dry_run = not args.execute
    print("Mode LLM : " + ("dry_run (substitut hors ligne)" if dry_run else f"Ollama {args.base_url}, modèle {args.model}"))
    print("Attaques : " + ("réelles sur " + args.target if args.attack_execute else "simulées (dry_run)"))

    try:
        result = compare(
            runs=args.runs,
            model=args.model,
            dry_run=dry_run,
            base_url=args.base_url,
            attack_execute=args.attack_execute,
            target=args.target,
        )
    except ValueError as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        sys.exit(2)

    json_path, md_path = write_outputs(result, args.output_dir)
    print(f"Résultats écrits dans {json_path}")
    print(f"Résumé Markdown écrit dans {md_path}")


if __name__ == "__main__":
    main()
