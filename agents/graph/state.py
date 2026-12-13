"""Schéma d'état partagé pour le graphe LangGraph."""

from __future__ import annotations

from typing import List, Dict, Any, Literal
from langgraph.graph import StateGraph, add_messages
from pydantic import BaseModel, Field


class GraphState(BaseModel):
    """État partagé entre tous les nœuds LangGraph.

    Ce dictionnaire TypifiedDict est passé de nœud en nœud
    via StateGraph. Chaque nœud peut lire et modifier les champs.
    """

    # Historique conversationnel LangGraph standard
    # Utilise le reducer 'add_messages' pour concaténer les listes
    messages: List[Any] = Field(default_factory=list, description="Historique conversationnel")

    # Derniers métriques lues depuis events.jsonl
    latest_monitor_metrics: Dict[str, Any] = Field(
        default_factory=dict, description "Dernières métriques de surveillance"
    )

    # Historique des scénarios d'attaque déjà joués
    attack_history: List[Dict[str, Any]] = Field(
        default_factory=list, description "Historique des attaques"
    )

    # Historique des actions de défense déjà prises
    defense_history: List[Dict[str, Any]] = Field(
        default_factory=list, description "Historique des défenses"
    )

    # Quel acteur doit agir ensuite
    next_actor: Literal["attacker", "defender", "end"] = Field(
        default="attacker", description "Prochain acteur à agir"
    )

 # Nombre d'itérations courantes
    iteration_count: int = Field(default=0, description "Compteur d'itérations actuel")

 # Nombre maximal d'itérations avant arrêt
    max_iterations: int = Field(default=10, description "Nombre maximal d'itérations")