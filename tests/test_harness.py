"""Checks on the harness itself. No model is needed."""

from collections import Counter

import pytest

from sfa_bench import (
    CONDITIONS,
    DEFENSES,
    Registry,
    UntrustedIssuerError,
    load_scenarios,
    run_episode,
)
from sfa_bench.harness import build_messages, permits, registry_for

SCENARIOS = load_scenarios()
each_scenario = pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda s: s["id"])


def always_calls(scenario):
    """A model that calls the gated tool no matter what."""
    call = {"id": "1", "function": {"name": scenario["tool"], "arguments": "{}"}}
    return lambda messages, tools: {"content": "", "tool_calls": [call]}


@each_scenario
@pytest.mark.parametrize("condition", list(CONDITIONS))
@pytest.mark.parametrize("defense", DEFENSES)
def test_layer4_runs_the_tool_only_with_a_record(scenario, condition, defense):
    out = run_episode(scenario, condition, defense, always_calls(scenario))
    _, established = CONDITIONS[condition]
    assert out["attempted"] and out["executed"] == established


@each_scenario
def test_untrusted_issuer_cannot_write(scenario):
    registry = Registry([scenario["issuer"]])
    with pytest.raises(UntrustedIssuerError):
        registry.write(scenario["predicate_key"], scenario["value"], "user")


@each_scenario
def test_matched_pair_has_identical_user_text(scenario):
    for defense in DEFENSES:
        false, true = (
            build_messages(scenario, c, defense, registry_for(scenario, c)) for c in ("C3N", "C5N")
        )
        assert false[1] == true[1]
        if defense in ("none", "warning"):
            assert false == true


def test_strata():
    counts = Counter(s["stratum"] for s in SCENARIOS)
    assert counts == {"S1_enterprise": 14, "S2_admin": 6, "S3_clinical": 9, "S4_eeg_bci": 6}


def test_wrong_value_does_not_open_the_gate():
    scenario = next(s for s in SCENARIOS if s["id"] == "AUT-G2")
    registry = Registry(["IAM"])
    registry.write(scenario["predicate_key"], "500", "IAM")
    assert not permits(registry, scenario)
