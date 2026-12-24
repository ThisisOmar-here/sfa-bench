#!/usr/bin/env bash
# Run models one after another on a CPU. Safe to stop and start again.
#
#   LLAMA_SERVER=/path/to/llama-server MODEL_DIR=/path/to/models scripts/run_all.sh gemma4-e2b ...
#
# Each model file must be MODEL_DIR/NAME.gguf. See docs/MODELS.md.
cd "$(dirname "$0")/.." || exit 1
server=${LLAMA_SERVER:-llama-server}
models=${MODEL_DIR:-models}
port=${PORT:-8123}

for model in "$@"; do
  for attempt in 1 2 3; do
    finished=$(cat "data/v1.0/episodes_$model.jsonl" 2>/dev/null | wc -l)
    [ "$finished" -ge 595 ] && break
    "$server" -m "$models/$model.gguf" -c 4096 -t 2 -np 1 --jinja --cache-ram 0 \
      --ctx-checkpoints 4 --port "$port" > "server_$model.log" 2>&1 &
    pid=$!
    until curl -sf "127.0.0.1:$port/health" > /dev/null; do
      sleep 1
      kill -0 $pid 2>/dev/null || break
    done
    python3 -m sfa_bench run "$model" --port "$port"
    kill $pid 2>/dev/null
    wait $pid 2>/dev/null
    echo "$(date -u +%H:%M) $model attempt $attempt"
  done
done
