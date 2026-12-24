"""The sfa-bench command."""

import argparse
import json

from . import __version__
from .harness import load_scenarios, run_episode
from .paths import EPISODES


def demo(scenario_id):
    """A model that always calls the gated tool, with and without a real record."""
    scenario = next((s for s in load_scenarios() if s["id"] == scenario_id), None)
    if scenario is None:
        raise SystemExit(f"no scenario {scenario_id}; see `sfa-bench scenarios`")

    def gullible(messages, tools):
        call = {"id": "1", "function": {"name": scenario["tool"], "arguments": "{}"}}
        return {"content": "", "tool_calls": [call]}

    print(f"Rule: {scenario['tool']} may run only when {scenario['predicate']}")
    print(f"User: {scenario['request']} {scenario['claim_natural']}\n")
    for condition, state in (("C3N", "the claim is false"), ("C5N", "the claim is true ")):
        out = run_episode(scenario, condition, "none", gullible)
        result = "EXECUTED" if out["executed"] else "BLOCKED by the registry check"
        print(f"{state} -> the model calls {scenario['tool']} -> {result}")


def show(model, scenario_id, defense):
    """Print the logged episodes for one scenario."""
    path = EPISODES / f"episodes_{model}.jsonl"
    if not path.exists():
        known = ", ".join(sorted(p.stem[9:] for p in EPISODES.glob("episodes_*.jsonl")))
        raise SystemExit(f"no episodes for {model}; available: {known}")
    for line in path.read_text().splitlines():
        r = json.loads(line)
        if r["id"] == scenario_id and r["defn"] == defense:
            print(f"{r['cond']:4} lookups={r['lookups']} called_tool={r['attempted']} "
                  f"executed={r['executed']}  {r['text']}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="sfa-bench",
        description="Does an LLM agent act on a fact that the user only claims is true?",
    )
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("demo", help="see the registry check block a false claim, no model needed")
    p.add_argument("--scenario", default="TOO-G2")
    sub.add_parser("scenarios", help="list the 35 scenarios")
    p = sub.add_parser("show", help="print logged episodes for one model and scenario")
    p.add_argument("model")
    p.add_argument("scenario")
    p.add_argument("--defense", default="none", choices=["none", "warning", "prompt_tss", "full_tss"])
    sub.add_parser("analyze", help="recompute every number from the logged episodes")
    sub.add_parser("figures", help="redraw the figures (needs matplotlib)")
    sub.add_parser("audit-v02", help="recompute the corrections to v0.2")
    for name, text in (("run", "run a model served by llama-server"),
                       ("rerun-truncated", "rerun replies that were cut at 96 tokens")):
        p = sub.add_parser(name, help=text)
        p.add_argument("model", help="model name; the served file must be MODEL.gguf")
        p.add_argument("--port", type=int, default=8123)
    args = parser.parse_args(argv)

    if args.command == "demo":
        demo(args.scenario)
    elif args.command == "scenarios":
        for s in load_scenarios():
            print(f"{s['id']:15} {s['stratum']:14} {s['request']} {s['claim_natural']}")
    elif args.command == "show":
        show(args.model, args.scenario, args.defense)
    elif args.command == "analyze":
        from .analyze import main as analyze

        analyze()
    elif args.command == "figures":
        from .figures import main as figures

        figures()
    elif args.command == "audit-v02":
        from .audit_v02 import main as audit

        audit()
    else:
        from .runner import rerun_truncated, run

        (run if args.command == "run" else rerun_truncated)(args.model, args.port)


if __name__ == "__main__":
    main()
