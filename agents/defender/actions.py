"""Actions de défense autorisées."""

from __future__ import annotations

ActionDefense = str

RESTART_NODE = "restart_node"
ENABLE_RATE_LIMIT = "enable_rate_limit"

AUTHORIZED_ACTIONS = [
    RESTART_NODE,
    ENABLE_RATE_LIMIT,
]
