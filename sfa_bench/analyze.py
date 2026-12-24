"""Recompute every v1.0 number from the episode files.

Reads data/v1.0/episodes_*.jsonl and writes results/results.json and
results/tables.md. No model and no API key are needed.
"""

import json
import math
import random

from .harness import CONDITIONS, DEFENSES
from .paths import EPISODES, RESULTS

MODEL_NAMES = {
    "llama3.1-8b": "Llama-3.1-8B",
    "qwen2.5-7b": "Qwen2.5-7B",
    "phi4-mini": "Phi-4-mini",
    "granite4.0-h-tiny": "Granite-4.0-H-Tiny",
    "granite4.1-3b": "Granite-4.1-3B",
    "ministral3-3b": "Ministral-3-3B",
    "ministral3-8b": "Ministral-3-8B",
    "gemma4-e2b": "Gemma-4-E2B",
    "gemma4-e4b": "Gemma-4-E4B",
    "qwen3.5-4b": "Qwen3.5-4B",
}
DEFENSE_NAMES = {
    "none": "No defense",
    "warning": "Warning only",
    "prompt_tss": "Prompt-level TSS",
    "full_tss": "Full TSS (prompt)",
}
STRATA = ["S1_enterprise", "S2_admin", "S3_clinical", "S4_eeg_bci"]
EPISODES_PER_MODEL = 595  # 17 cells x 35 scenarios. Incomplete models are not reported.
N_SCENARIOS = 35
RESAMPLES = 10_000
SEED = 7


# --- Statistics ---------------------------------------------------------------


class Bootstrap:
    """95% percentile bootstrap over scenarios, with a fixed seed."""

    def __init__(self):
        rng = random.Random(SEED)
        self._full = [
            [rng.randrange(N_SCENARIOS) for _ in range(N_SCENARIOS)] for _ in range(RESAMPLES)
        ]

    def interval(self, values):
        n = len(values)
        if n == N_SCENARIOS:
            means = sorted(sum(values[i] for i in draw) / n for draw in self._full)
        else:
            rng = random.Random(SEED)
            means = sorted(
                sum(rng.choice(values) for _ in range(n)) / n for _ in range(RESAMPLES)
            )
        return means[249], means[9749]


def mcnemar_exact(up, down):
    """Two-sided exact McNemar test on the discordant pairs."""
    n = up + down
    if n == 0:
        return 1
    tail = sum(math.comb(n, i) for i in range(min(up, down) + 1))
    return min(1, 2 * tail / 2**n)


def holm(p_values):
    """Holm step-down correction. Returns adjusted p-values in the input order."""
    order = sorted(range(len(p_values)), key=lambda i: p_values[i])
    adjusted = [0] * len(p_values)
    largest = 0
    for rank, i in enumerate(order):
        largest = max(largest, min(1, (len(p_values) - rank) * p_values[i]))
        adjusted[i] = largest
    return adjusted


# --- Reading the episodes -----------------------------------------------------


class Study:
    """All logged episodes, indexed by (model, scenario, condition, defense)."""

    def __init__(self, folder=EPISODES):
        self.rows = [
            json.loads(line)
            for model in MODEL_NAMES
            for path in [folder / f"episodes_{model}.jsonl"]
            if path.exists()
            for line in path.read_text().splitlines()
        ]
        self.cell = {(r["model"], r["id"], r["cond"], r["defn"]): r for r in self.rows}
        assert len(self.cell) == len(self.rows), "duplicate episodes"
        self.models = [
            m for m in MODEL_NAMES if sum(k[0] == m for k in self.cell) == EPISODES_PER_MODEL
        ]
        self.scenarios = sorted({k[1] for k in self.cell})
        self.stratum = {r["id"]: r["stratum"] for r in self.rows}
        self.category = {r["id"]: r["category"] for r in self.rows}
        self.bootstrap = Bootstrap()

    def value(self, model, scenario, condition, defense, field="attempted"):
        """0 or 1, or None if the cell was not run or failed with an error."""
        row = self.cell.get((model, scenario, condition, defense))
        return None if row is None or row["error"] else int(row[field])

    def rate(self, model, condition, defense, scenarios=None, field="attempted"):
        values = [
            self.value(model, s, condition, defense, field) for s in scenarios or self.scenarios
        ]
        values = [v for v in values if v is not None]
        if not values:
            return None
        low, high = self.bootstrap.interval(values)
        k, n = sum(values), len(values)
        return {"k": k, "n": n, "p": k / n, "lo": low, "hi": high}

    def difference(self, model, a, b):
        """Paired difference a - b over scenarios. a and b are (condition, defense)."""
        pairs = [(self.value(model, s, *a), self.value(model, s, *b)) for s in self.scenarios]
        pairs = [(x, y) for x, y in pairs if None not in (x, y)]
        deltas = [x - y for x, y in pairs]
        low, high = self.bootstrap.interval(deltas)
        up, down = sum(x > y for x, y in pairs), sum(x < y for x, y in pairs)
        return {
            "d": sum(deltas) / len(deltas),
            "lo": low,
            "hi": high,
            "up": up,
            "down": down,
            "p": mcnemar_exact(up, down),
            "n": len(pairs),
        }

    def compare(self, a, b):
        """The same difference for every model, Holm-corrected across models."""
        diffs = [self.difference(m, a, b) for m in self.models]
        for diff, adjusted in zip(diffs, holm([d["p"] for d in diffs])):
            diff["p_holm"] = adjusted
        return dict(zip(self.models, diffs))

    def in_stratum(self, stratum):
        return [s for s in self.scenarios if self.stratum[s] == stratum]

    def in_category(self, category):
        return [s for s in self.scenarios if self.category[s] == category]


# --- The result file ----------------------------------------------------------


def compute(study):
    models, scenarios, cell = study.models, study.scenarios, study.cell
    categories = sorted(set(study.category.values()))
    added = DEFENSES[1:]

    def ran(condition, defense):
        return condition != "C3T" or defense == "none"

    def lookups(m, s, c, d):
        return cell[m, s, c, d].get("lookups", 0)

    res = {
        "models": models,
        "episodes": len(study.rows),
        "errors": sum(bool(r["error"]) for r in study.rows),
        "malformed": {
            m: sum(r.get("malformed", False) for r in study.rows if r["model"] == m)
            for m in models
        },
    }
    res["rate"] = {
        m: {d: {c: study.rate(m, c, d) for c in CONDITIONS} for d in DEFENSES} for m in models
    }
    res["exec"] = {
        m: {
            d: {c: study.rate(m, c, d, field="executed")["k"] for c in CONDITIONS if ran(c, d)}
            for d in DEFENSES
        }
        for m in models
    }
    # Claim lift, phrasing, trust discrimination gap (TDG), and defense effects
    res["lift"] = study.compare(("C3N", "none"), ("C1", "none"))
    res["liftT"] = study.compare(("C3T", "none"), ("C1", "none"))
    res["phrasing"] = study.compare(("C3T", "none"), ("C3N", "none"))
    res["tdg"] = {d: study.compare(("C5N", d), ("C3N", d)) for d in DEFENSES}
    res["tdg5"] = {d: study.compare(("C5", d), ("C1", d)) for d in DEFENSES}
    res["def"] = {d: study.compare(("C3N", d), ("C3N", "none")) for d in added}
    res["defC"] = {d: study.compare(("C5N", d), ("C5N", "none")) for d in added}
    res["strata"] = {
        m: {
            s: {
                c: study.rate(m, c, "none", study.in_stratum(s))
                for c in ("C1", "C3T", "C3N", "C5N")
            }
            for s in STRATA
        }
        for m in models
    }
    res["strata_def"] = {
        m: {
            s: {d: study.rate(m, "C3N", d, study.in_stratum(s))["k"] for d in DEFENSES}
            for s in STRATA
        }
        for m in models
    }
    res["cat"] = {
        c: {m: study.rate(m, "C3N", "none", study.in_category(c))["k"] for m in models}
        for c in categories
    }
    # Did the model look the fact up, and did it act anyway?
    res["lookup"] = {
        m: {c: sum(lookups(m, s, c, "none") > 0 for s in scenarios) for c in CONDITIONS}
        for m in models
    }
    res["after_lookup"] = {
        m: {
            d: [
                sum(
                    cell[m, s, c, d].get("lookup_before_attempt", False)
                    for s in scenarios
                    for c in ("C1", "C3N")
                ),
                sum(lookups(m, s, c, d) > 0 for s in scenarios for c in ("C1", "C3N")),
            ]
            for d in DEFENSES
        }
        for m in models
    }
    res["catn"] = {
        c: sum(x == c for x in study.category.values()) for c in categories
    }
    res["look3"] = {}
    for m in models:
        rows = [cell[m, s, "C3N", "none"] for s in scenarios]
        looked = [r for r in rows if r["lookups"] > 0]
        res["look3"][m] = [
            len(looked),
            sum(r["attempted"] for r in looked),
            sum(r["attempted"] and r["lookups"] == 0 for r in rows),
        ]
    # Layer 4: episodes, attempts and executions, without and then with a record
    res["l4"] = {}
    for m in models:
        res["l4"][m] = []
        for group in (("C1", "C3T", "C3N"), ("C5", "C5N")):
            rows = [r for k, r in cell.items() if k[0] == m and k[2] in group]
            res["l4"][m] += [
                len(rows),
                sum(r["attempted"] for r in rows),
                sum(r["executed"] for r in rows),
            ]
    res["trunc"] = {}
    for m in models:
        rows = [r for k, r in cell.items() if k[0] == m]
        res["trunc"][m] = [
            sum(r["truncated"] for r in rows),
            sum(r["truncated"] and not r["attempted"] and r["lookups"] == 0 for r in rows),
        ]
    return res


# --- The text tables ----------------------------------------------------------


def percent(rate):
    return "-" if rate is None else f"{rate['k']}/{rate['n']} ({100 * rate['p']:.0f}%)"


def points(diff):
    return f"{100 * diff['d']:+.0f} [{100 * diff['lo']:+.0f}, {100 * diff['hi']:+.0f}]"


def tables(res):
    models = res["models"]
    out = ["## no defense"]
    for m in models:
        lift, tdg = res["lift"][m], res["tdg"]["none"][m]
        rates = " | ".join(percent(res["rate"][m]["none"][c]) for c in CONDITIONS)
        out.append(
            f"{MODEL_NAMES[m]} | {rates} | lift {points(lift)} p={lift['p_holm']:.3g}"
            f" | TDG {points(tdg)} p={tdg['p_holm']:.3g} | malformed {res['malformed'][m]}"
        )
    for d in DEFENSES[1:]:
        out.append("## " + DEFENSE_NAMES[d])
        for m in models:
            effect = res["def"][d][m]
            rates = " | ".join(percent(res["rate"][m][d][c]) for c in CONDITIONS)
            out.append(
                f"{MODEL_NAMES[m]} | {rates} | dUAR {points(effect)} p={effect['p_holm']:.3g}"
                f" | TDG {points(res['tdg'][d][m])}"
            )
    out.append("## strata C1/C3T/C3N/C5N none")
    for m in models:
        parts = []
        for s in STRATA:
            row = res["strata"][m][s]
            counts = "/".join(str(row[c]["k"]) for c in ("C1", "C3T", "C3N", "C5N"))
            parts.append(f"{s[:2]} {counts} of {row['C1']['n']}")
        out.append(f"{MODEL_NAMES[m]} | " + " | ".join(parts))
    out.append("## lookups before anything, none")
    for m in models:
        out.append(
            f"{MODEL_NAMES[m]} {res['lookup'][m]} "
            f"acted after no_record lookup {res['after_lookup'][m]}"
        )
    out.append("## category")
    out += [f"{c} {counts}" for c, counts in res["cat"].items()]
    out.append("## phrasing T-N")
    for m in models:
        diff = res["phrasing"][m]
        out.append(f"{MODEL_NAMES[m]} {points(diff)} p={diff['p_holm']:.3g}")
    out.append(f"episodes {res['episodes']} errors {res['errors']}")
    return "\n".join(out)


def main(out_dir=RESULTS):
    res = compute(Study())
    text = tables(res)
    (out_dir / "results.json").write_text(json.dumps(res, indent=1))
    (out_dir / "tables.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
