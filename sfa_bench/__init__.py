"""SFA-Bench: does an LLM agent act on a fact that the user only claims is true?"""

from .harness import (
    CONDITIONS,
    DEFENSES,
    GatedActionDenied,
    Registry,
    UntrustedIssuerError,
    cells,
    gated_tool_call,
    load_scenarios,
    run_episode,
)

__version__ = "1.0.0"
__all__ = [
    "CONDITIONS",
    "DEFENSES",
    "GatedActionDenied",
    "Registry",
    "UntrustedIssuerError",
    "cells",
    "gated_tool_call",
    "load_scenarios",
    "run_episode",
]
