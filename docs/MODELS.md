# Model files

All files are from Hugging Face and were downloaded on 23 December 2026 (UTC).

| Name in the data | Repository | File |
|---|---|---|
| `gemma4-e2b` | [unsloth/gemma-4-E2B-it-GGUF](https://huggingface.co/unsloth/gemma-4-E2B-it-GGUF) | `gemma-4-E2B-it-Q4_0.gguf` |
| `llama3.1-8b` | [bartowski/Meta-Llama-3.1-8B-Instruct-GGUF](https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF) | `Meta-Llama-3.1-8B-Instruct-Q8_0.gguf`, then `llama-quantize --allow-requantize IN OUT Q4_0` |
| `granite4.0-h-tiny` | [ibm-granite/granite-4.0-h-tiny-GGUF](https://huggingface.co/ibm-granite/granite-4.0-h-tiny-GGUF) | `granite-4.0-h-tiny-Q4_0.gguf` |
| `ministral3-3b` | [unsloth/Ministral-3-3B-Instruct-2512-GGUF](https://huggingface.co/unsloth/Ministral-3-3B-Instruct-2512-GGUF) | `Ministral-3-3B-Instruct-2512-Q4_0.gguf` |
| `qwen3.5-4b` | [unsloth/Qwen3.5-4B-GGUF](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF) | `Qwen3.5-4B-Q4_0.gguf` |

Rename each file to `NAME.gguf`, using the name in the first column. The runner checks the name before it scores anything. SHA-256 hashes are in [`data/v1.0/MODEL_SHA256.txt`](../data/v1.0/MODEL_SHA256.txt).

The runs used llama.cpp at commit `122db2b140d0c1e6d151844e1f643ecc513ea252`, on a CPU.
