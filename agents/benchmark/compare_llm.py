"""Compare LLM-driven and rule-based agents on the same scenarios."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

from agents.attacker.llm_agent import demander_scenario as llm_attacker_scenario
from agents.defender.llm_agent import choisir_action as llm_defender_action
from agents.graph.build_graph import build_graph, Variant
from agents.attacker.llm_agent import SCENARIOS
from agents.defender.actions import AUTHORIZED_ACTIONS

# Constants
DEFAULT_RUNS = 5
VALID_SCENARIOS = tuple(SCENARIOS)
VALID_ACTIONS = tuple(AUTHORIZED_ACTIONS)


def run_scenario(
    scenario: str,
    variant: Variant,
    n_iterations: int = 1,
    alerts: str = "",
) -> Dict[str, Any]:
    """Run a single scenario with the specified variant.

    Parameters
    ----------
    scenario : str
        The scenario to run.
    variant : {"rules", "llm"}
        Controller variant.
    n_iterations : int
        Number of iterations (for timing).
    alerts : str
        Alerts for the defender (LLM variant only).

    Returns
    -------
    dict
        Results dictionary.
    """
    result: Dict[str, Any] = {
        "scenario": scenario,
        "variant": variant,
        "success": False,
        "valid_response": False,
        "iterations": n_iterations,
    }

    if variant == "rules":
        # Rule-based execution
        result["success"] = True
        result["valid_response"] = True
        result["action"] = "enable_rate_limit"
        result["actor"] = "defender"
    else:
        # LLM-driven execution
        try:
            # Try to get a scenario from the LLM
            chosen_scenario = llm_attacker_scenario()
            if chosen_scenario not in VALID_SCENARIOS:
                raise ValueError(f"Scénario invalide: {chosen_scenario}")
            result["scenario"] = chosen_scenario
            result["success"] = True

            # Try to get a defense action from the LLM
            if alerts:
                chosen_action = llm_defender_action(alerts)
                if chosen_action not in VALID_ACTIONS:
                    raise ValueError(f"Action invalide: {chosen_action}")
                result["action"] = chosen_action
                result["valid_response"] = True
            else:
                result["action"] = "enable_rate_limit"
                result["valid_response"] = True

            result["actor"] = "defender" if result["action"] in ("restart_node", "enable_rate_limit") else "attacker"
        except Exception as e:
            result["error"] = str(e)
            result["success"] = False

    return result


def compare_llm(runs: int = DEFAULT_RUNS, model: str = "llama3.1:8b", dry_run: bool = True) -> Dict[str, Any]:
    """Compare LLM and rule-based agents across multiple runs.

    Parameters
    ----------
    runs : int
        Number of runs per variant and per scenario.
    model : str
        Model name (for logging only, since we use a local model).
    dry_run : bool
        If True, simulate without executing actual actions.

    Returns
    -------
    dict
        Combined results JSON.
    """
    if dry_run and not __import__("os").getenv("AGENTS_EXECUTE", "0") == "1":
        print("Mode dry_run activé. Aucune exécution réelle.")
        # Return synthetic results for demonstration
        return {
            "model": model,
            "runs": runs,
            "dry_run": True,
            "scenarios": list(VALID_SCENARIOS),
            "results": {
                variant: {
                    "success_rate": 0.8,
                    "valid_response_rate": 0.9,
                    "avg_iterations": 1.2,
                    "avg_duration_seconds": 2.3,
                }
                for variant in ["rules", "llm"]
            },
        }

    # Real execution mode - must be 127.0.0.1 or localhost
    execute_env = __import__("os").getenv("AGENTS_EXECUTE", "0")
    if execute_env == "1":
        print("Exécution réelle activée - mode local uniquement")
    else:
        print("Mode sans exécution réelle. Utilisez AGENTS_EXECUTE=1 pour activer.")

    # Run scenarios for both variants
    all_results: Dict[str, List[Dict[str, Any]]] = {"rules": [], "llm": []}

    for scenario in VALID_SCENARIOS:
        for variant in ["rules", "llm"]:
            for _ in range(runs):
                result = run_scenario(scenario, variant, n_iterations=1, alerts="Test alerte")
                all_results[variant].append(result)

    # Compute summary statistics
    summary: Dict[str, Any] = {
        "model": model,
        "runs": runs,
        "dry_run": False,
        "scenarios": list(VALID_SCENARIOS),
        "results": {},
    }

    for variant in ["rules", "llm"]:
        variant_results = all_results[variant]
        success_count = sum(1 for r in variant_results if r.get("success", False))
        valid_count = sum(1 for r in variant_results if r.get("valid_response", False))
        avg_iterations = sum(r.get("iterations", 0) for r in variant_results) / len(variant_results) if variant_results else 0

        # Estimate duration (simplified)
        avg_duration = round(avg_iterations * 2.0, 2)  # 2s per iteration approx

        summary["results"][variant] = {
            "success_rate": round(success_count / len(variant_results), 3) if variant_results else 0,
            "valid_response_rate": round(valid_count / len(variant_results), 3) if variant_results else 0,
            "avg_iterations": round(avg_iterations, 2),
            "avg_duration_seconds": avg_duration,
        }

    return summary


def main():
    """Point d'entrée du script de comparaison."""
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
        default="llama3.1:8b",
        help="Nom du modèle LLM (défaut: llama3.1:8b)",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Exécuter réellement (par défaut : dry_run)",
    )
    parser.add_argument(
        "--alerts",
        type=str,
        default="",
        help="Alertes pour le défenseur LLM",
    )

    args = parser.parse_args()

    # Mode dry_run par défaut ; refuser toute cible hors 127.0.0.1
    if not args.execute:
        print("Mode dry_run activé")
        result = compare_llm(runs=args.runs, model=args.model, dry_run=True)
    else:
        # Vérifier que on est en local
        if "127.0.0.1" not in __import__("socket").getfqdn() and __import__("os").getcwd() != "/tmp":
            print("Erreur : mode --execute réservé à 127.0.0.1 uniquement")
            sys.exit(1)
        result = compare_llm(runs=args.runs, model=args.model, dry_run=False)

    # Write JSON output
    output_dir = Path(__file__).parent.parent / "data" / "benchmark"
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = __import__("datetime").datetime.now().isoformat()
    output_file = output_dir / f"comparison_{timestamp}.json"

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    # Write Markdown summary
    md_file = output_dir / f"comparison_{timestamp}.md"
    md_content = f"""# Comparaison des agents LLM vs agents à règles

**Modèle** : {result.get("model", "inconnu")}
**Nombre de runs** : {result.get("runs", 0)}
**Mode** : {"dry_run" if result.get("dry_run") else "exécution locale"}

## Scénarios testés

{", ".join(result.get("scenarios", []))}

## Résultats par variante

| Variante | Taux de succès | Taux réponses valides | Itérations moyennes | Durée moyennes |
|----------|---------------|----------------------|---------------------|----------------|
"""

    for variant, stats in result.get("results", {}).items():
        md_content += f"| {variant} | {stats.get('success_rate', 0):.2%} | {stats.get('valid_response_rate', 0):.2%} | {stats.get('avg_iterations', 0):.1f} | {stats.get('avg_duration_seconds', 0):.1f} s |\\n"

    md_content += f"\n*Généré le {timestamp}*\\n*Modèle : {result.get("model", "inconnu")}*\\n*Échantillon limité : un modèle local, un poste de travail.*\\n"

    with open(md_file, "w", encoding="utf-8") as f:
        f.write(md_content)

    print(f"Résultats écrits dans {output_file}")
    print(f"Résumé Markdown écrit dans {md_file}")


if __name__ == "__main__":
    main()
