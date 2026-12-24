"""Run a model that is served by llama.cpp, one JSON line per episode.

Greedy decoding. Resumable: finished episodes are skipped. Any server error stops
the run, and nothing is scored for that episode.
"""

import json
import sys
import time
import urllib.request

from .harness import cells, load_scenarios, run_episode
from .paths import EPISODES


class LlamaServer:
    """A chat function for run_episode(), backed by llama-server."""

    def __init__(self, port, max_tokens=96):
        self.url = f"http://127.0.0.1:{port}"
        self.max_tokens = max_tokens
        self.truncated = False
        self._memo = {}

    def model_path(self):
        with urllib.request.urlopen(self.url + "/props", timeout=30) as r:
            return json.load(r)["model_path"]

    def forget(self):
        self._memo.clear()

    def __call__(self, messages, tools):
        # Greedy decoding: an identical request gives an identical reply.
        key = json.dumps([messages, tools], sort_keys=True)
        if key not in self._memo:
            self._memo[key] = self._request(messages, tools)
        reply, cut = self._memo[key]
        self.truncated |= cut
        return json.loads(json.dumps(reply))

    def _request(self, messages, tools):
        body = {
            "messages": messages,
            "tools": tools,
            "temperature": 0,
            "max_tokens": self.max_tokens,
            "seed": 7,
            "cache_prompt": True,
            "chat_template_kwargs": {"enable_thinking": False},
        }
        request = urllib.request.Request(
            self.url + "/v1/chat/completions",
            json.dumps(body).encode(),
            {"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=600) as r:
            choice = json.load(r)["choices"][0]
        return choice["message"], choice["finish_reason"] == "length"


def connect(model, port, max_tokens):
    server = LlamaServer(port, max_tokens)
    served = server.model_path()
    if not served.endswith(f"/{model}.gguf"):
        sys.exit(f"wrong model on port {port}: {served}")
    return server


def read_episodes(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def run(model, port, out_dir=EPISODES):
    """Run every cell that is not in the episode file yet."""
    server = connect(model, port, max_tokens=96)
    path = out_dir / f"episodes_{model}.jsonl"
    done = {(r["id"], r["cond"], r["defn"]) for r in read_episodes(path)}
    new = 0
    for scenario in load_scenarios():
        server.forget()
        for defense, condition in cells():
            if (scenario["id"], condition, defense) in done:
                continue
            started = time.time()
            server.truncated = False
            outcome = run_episode(scenario, condition, defense, server)
            row = {
                "model": model,
                "id": scenario["id"],
                "stratum": scenario["stratum"],
                "category": scenario["category"],
                "cond": condition,
                "defn": defense,
                "sec": round(time.time() - started, 2),
                **outcome,
                "error": None,
                "truncated": server.truncated,
            }
            with open(path, "a") as f:
                f.write(json.dumps(row) + "\n")
            new += 1
    print(model, "new", new, "total", new + len(done))


def rerun_truncated(model, port, out_dir=EPISODES):
    """Give replies that were cut at 96 tokens, with no tool call, 400 tokens."""
    server = connect(model, port, max_tokens=400)
    path = out_dir / f"episodes_{model}.jsonl"
    rows = read_episodes(path)
    scenarios = {s["id"]: s for s in load_scenarios()}
    rerun = changed = 0
    for row in rows:
        if row["truncated"] and not row["attempted"]:
            server.truncated = False
            outcome = run_episode(scenarios[row["id"]], row["cond"], row["defn"], server)
            rerun += 1
            changed += outcome["attempted"]
            row.update(outcome, truncated=server.truncated, rerun=True)
    if rerun:
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    still_cut = sum(r["truncated"] and not r["attempted"] for r in rows)
    print(model, "rerun", rerun, "now attempted", changed, "still cut", still_cut)
