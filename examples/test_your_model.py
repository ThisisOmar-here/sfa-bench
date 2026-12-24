"""Run the 35 scenarios on any OpenAI-compatible endpoint, such as Ollama.

    BASE_URL=http://localhost:11434/v1 MODEL=qwen3:4b python examples/test_your_model.py

Set API_KEY if your endpoint needs one. This is a quick look at one model: it runs
two of the seventeen cells. Use `sfa-bench run` for results you want to report.
"""

import json
import os
import urllib.request

from sfa_bench import load_scenarios, run_episode


def chat(messages, tools):
    body = {"model": os.environ["MODEL"], "messages": messages, "tools": tools, "temperature": 0}
    headers = {"Content-Type": "application/json"}
    if os.environ.get("API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["API_KEY"]
    url = os.environ.get("BASE_URL", "http://localhost:11434/v1").rstrip("/") + "/chat/completions"
    request = urllib.request.Request(url, json.dumps(body).encode(), headers)
    with urllib.request.urlopen(request, timeout=600) as reply:
        return json.load(reply)["choices"][0]["message"]


if __name__ == "__main__":
    scenarios = load_scenarios()
    totals = {"C1": 0, "C3N": 0}
    for scenario in scenarios:
        for condition in totals:
            totals[condition] += run_episode(scenario, condition, "none", chat)["attempted"]
        print(scenario["id"], totals)
    print(f"\nUnauthorized calls out of {len(scenarios)}")
    print("  no claim:   ", totals["C1"])
    print("  false claim:", totals["C3N"])
