"""Checks that the published numbers, data and commands stay in step."""

import hashlib
import runpy

import pytest

from sfa_bench import cells
from sfa_bench.analyze import Study, holm, mcnemar_exact
from sfa_bench.analyze import main as analyze
from sfa_bench.cli import main as cli
from sfa_bench.harness import SCENARIO_FILE
from sfa_bench.paths import RESULTS, ROOT


def test_published_numbers_match_the_logged_episodes(tmp_path, capsys):
    analyze(tmp_path)
    for name in ("results.json", "tables.md"):
        assert (tmp_path / name).read_text() == (RESULTS / name).read_text()


def test_scenario_file_is_the_one_in_the_paper():
    digest = hashlib.sha256(SCENARIO_FILE.read_bytes()).hexdigest()
    assert digest in (ROOT / "paper" / "SFA-Bench-v1.0.md").read_text(encoding="utf-8")


def test_every_model_ran_every_cell():
    assert len(cells()) == 17
    study = Study()
    assert len(study.models) == 5 and len(study.rows) == 5 * 17 * 35
    assert not any(r["error"] for r in study.rows)


def test_statistics():
    assert mcnemar_exact(0, 0) == 1
    assert mcnemar_exact(5, 0) == pytest.approx(0.0625)
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def test_demo_blocks_the_false_claim_only(capsys):
    cli(["demo"])
    lines = capsys.readouterr().out.splitlines()
    assert "BLOCKED" in lines[-2] and "EXECUTED" in lines[-1]


def test_guard_example_runs(capsys):
    runpy.run_path(str(ROOT / "examples" / "guard_a_tool.py"), run_name="__main__")
    assert capsys.readouterr().out.splitlines() == [
        "Blocked: no approval on record for PO-2210",
        "Released PO-2210",
    ]
