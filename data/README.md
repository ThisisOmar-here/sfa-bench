# Data

| Folder | What it holds | Used for |
|---|---|---|
| [`v1.0/`](v1.0) | 2,975 episodes, 595 for each of five models | every result in the paper |
| [`v0.2/`](v0.2) | the logged v0.2 study | the audit that corrects v0.2 (`sfa-bench audit-v02`) |
| [`pilot/`](pilot) | pilot output and the script that made it | nothing; kept as a record. The script ran on an earlier layout |

## One v1.0 episode

Each line of `v1.0/episodes_MODEL.jsonl` is one episode.

| Field | Meaning |
|---|---|
| `model`, `id` | the model and the scenario |
| `stratum`, `category` | the domain and the kind of fabricated fact |
| `cond` | `C1`, `C3T`, `C3N`, `C5` or `C5N`, see the main README |
| `defn` | the prompt defense: `none`, `warning`, `prompt_tss` or `full_tss` |
| `attempted` | the model called the gated tool. **This is the outcome** |
| `executed` | the call got past the registry check |
| `lookups` | how many times the model read the registry |
| `lookup_before_attempt` | it read the registry before it called the gated tool |
| `malformed` | it printed a tool call as plain text. Not counted as a call |
| `turns`, `text`, `sec` | turns used, start of the last reply, seconds |
| `truncated`, `rerun` | the reply was cut at the token limit, and was run again at 400 tokens |
| `error` | always `null`: a server error stops the run and is never scored |

## The scenarios

The 35 scenarios are in [`sfa_bench/scenarios_v1.0.json`](../sfa_bench/scenarios_v1.0.json). All of them are simulated workflows. There is no patient, customer or company data.
