"""État partagé du graphe LangGraph, transmis de nœud en nœud.

Les listes `*_history` utilisent un reducer `operator.add` : chaque nœud renvoie
seulement les entrées qu'il ajoute, LangGraph les concatène.
"""

from __future__ import annotations

import operator
from typing import Annotated, Any, Literal, TypedDict


class GraphState(TypedDict, total=False):
    # Compteur d'itérations du contrôleur et plafond
    iteration: int
    max_iterations: int

    # Cibles (URLs RPC des nœuds) et mode (False = dry_run, True = actions réelles locales)
    targets: list[str]
    execute: bool

    # Surveillance : échecs consécutifs par nœud, dernières métriques, alertes actives
    failure_counts: dict[str, int]
    latest_metrics: list[dict[str, Any]]
    alerts: list[dict[str, Any]]

    # Historiques (concaténés à chaque passage)
    attack_history: Annotated[list[dict[str, Any]], operator.add]
    defense_history: Annotated[list[dict[str, Any]], operator.add]
    decisions: Annotated[list[dict[str, Any]], operator.add]

    # Dernier acteur qui a agi, et décision courante du contrôleur
    last_actor: Literal["attacker", "defender", "controller", ""]
    next_actor: Literal["attacker", "defender", "end"]
