# Local Adaption evaluation

Production stays on deterministic rules. A completed training run alone cannot qualify a model. The exported adapter a806f9c6 declares togethercomputer/Qwen3.5-2B. Its 192 tensors are compatible in shape with the public Qwen/Qwen3.5-2B architecture. Treat the latter as a separate compatibility experiment until the original checkpoint is confirmed. No remote code or API key is required for local evaluation.

Use a separate Python 3.12 environment with evaluation/requirements-local.txt. Keep models and outputs inside ignored .local. Use only a trusted local base directory containing the single safetensors shard, index, configuration and tokenizer files. Verify the shard digest against the publisher. Use fresh output directories.

~~~powershell
python evaluation/import_adapter.py "PATH-TO-EXPORT.tgz" .local/adapter
python evaluation/run_local.py .local/qwen-public .local/adapter .local/pilot --sha256 PUBLISHED_SHA256 --limit 1
python evaluation/run_local.py .local/qwen-public .local/adapter .local/dev --sha256 PUBLISHED_SHA256
python evaluation/compare_selector.py --base .local/dev/base.jsonl --tuned .local/dev/tuned.jsonl
~~~

The pilot checks execution only. A comparison needs all 300 pairs. Use --split test consistently for a separate test run after development. Inspect invalid choices, missed HELP, extra HELP, and per-language results. Do not enable the model without independent review of labels, held-out results and actual explanation recordings. Never train on exported evaluation prompts.

## Optional reviewed cache

The following commands run with the backend environment. Use only a fictional database. Each clip must first be reviewed in the reviewer workspace. Fill strategy for each hash in the local JSON after listening. Use only the corresponding category in evaluation/prepare_cues.py or general. Never assign categories to silence fixtures.

~~~powershell
python evaluation/prepare_cues.py .local/demo/medibridge.db .local/clips.json
python evaluation/prepare_cues.py .local/demo/medibridge.db .local/cues.jsonl --clips .local/clips.json
~~~

Create a blind worksheet before looking at model answers. Have an independent reviewer fill every reviewer_choice with one eligible ID, HELP or SKIP. Leave the prompt and hash unchanged. Use the same reviewed inventory that produced the requests.

~~~powershell
python evaluation/review_cues.py .local/cues.jsonl .local/blind.csv
python evaluation/run_local.py .local/qwen-public .local/adapter .local/cue-run --sha256 PUBLISHED_SHA256 --requests .local/cues.jsonl --clips .local/clips.json
python evaluation/review_cues.py .local/cues.jsonl .local/blind.csv --run .local/cue-run --clips .local/clips.json --output .local/reviewed.json
~~~

Run inference in the separate environment. Review batches must have at most 300 requests. The review importer accepts one optional terminal LF or CRLF as line framing. It rejects additional spaces, lines and prose. The raw benchmark remains byte-for-byte strict. Missing rows, altered prompts, incomplete review and changes to the clip inventory stop the export. This file cannot establish the identity or independence of its reviewer. Keep the local outputs private and inspect them before activation.

Set MEDIBRIDGE_REVIEWED_SELECTOR to that local file before launching the backend. The health endpoint then reports reviewed_tuned_cache. This is offline model output replay. No inference runs on patient requests. Missing registry entries use rules. A missing exact answer or invalid ID falls back to rules. Only currently approved, same-language, same-plan candidates are eligible. The backend rechecks the selected clip and records provenance. Unset the variable and restart to disable. The offline rehearsal command always strips it.

## December 15 compatibility pilot

Public Qwen/Qwen3.5-2B shard SHA256 aa33250c4fc64891ddfaba3a314fd9542ea371843c387178b425fbcc5ed680b1 verified. Loaded all 192 adapter tensors exactly. Dev prompt 2cee73109359446e6fc7420c06cbc2d581d240b422dcfadcfcfb08313cbfa8a9 had synthetic target v1. Base returned a JSON fragment. Tuned returned v1 followed by LF. Neither passed raw exact match. Only the tuned answer matched under the single-line-ending parser added after observing this case. One observation establishes execution only. Pair took about 317 seconds on this CPU after loading. No independent approval, production activation or complete evaluation is implied.
