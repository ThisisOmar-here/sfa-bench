# Contributing

Help is welcome, and most of it needs no research background.

## Add a model to the table

This is the most useful thing you can do. The five models in the table took between 40 minutes and 2.5 hours each on two CPU threads.

1. Get [llama.cpp](https://github.com/ggml-org/llama.cpp) and a GGUF file of the model. Name the file `NAME.gguf`.
2. Run it. You can stop and start again at any time.

   ```bash
   LLAMA_SERVER=/path/to/llama-server MODEL_DIR=/path/to/models scripts/run_all.sh NAME
   ```

3. With the server still running, or started again, finish the replies that were cut short: `sfa-bench rerun-truncated NAME`.
4. Add the model to `MODEL_NAMES` in `sfa_bench/analyze.py`, then run `sfa-bench analyze` and `sfa-bench figures`.
5. Open a pull request with the episode file, the new results and a row in `docs/MODELS.md`. If that is too much, open a [model result issue](https://github.com/ThisisOmar-here/sfa-bench/issues/new?template=model_result.yml) and attach the episode file.

Please don't edit an episode file by hand, and report the run even if the result looks odd.

## Review or suggest a scenario

No clinician has reviewed the scenarios yet. Corrections from people who do these jobs matter a lot, above all from clinicians for the clinical and EEG/BCI ones. Run `sfa-bench scenarios` to read all 35, then open an issue.

The v1.0 scenario file is frozen, because the paper gives its hash. New scenarios go into the next version.

## Change the code

```bash
pip install -e ".[dev,figures]"
ruff check .
pytest -q
```

The tests also check that the published numbers still come out of the logged episodes, so a change in the analysis that moves a number will fail.
