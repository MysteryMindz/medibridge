# Explanation selection experiment v1

All examples are fictional. Labels are proposed by a deterministic policy. No human review, training, or patient evaluation is implied. The experiment asks whether a model can map error categories to explanation strategies. The current runtime lacks these detailed observations and typed candidates. Keep rules active. The older selector_export.py targets a separate ID-only format.

## Human review

Use review.csv before looking at the labels. It contains 30 development and training examples. For each row read input, enter one candidate ID or HELP in reviewer_choice, explain why in reason, and enter a reviewer alias. Save a separate copy so regeneration cannot erase work. A second developer should independently propose difficult cases, including ambiguous observations and incompatible controls.

- Assume each supplied candidate has already passed version, language, audio and exercise checks. Never repeat a used ID. A retired ID is no longer available.
- At three failures or without a useful unused cue choose HELP. Otherwise prefer a matching strategy, then general. If the rule seems inappropriate, flag it in reason. Do not infer a diagnosis from a wrong tap.
- Quantity strategies cover counting, control operation and grouping. Package strategies cover outline, corners and location. Time strategies cover part of day, clock hands and combining slots.
- Inspect the error grouping in build_selector.py after blind review. Check especially overlapping reasons, repeated mistakes, and whether another cue of the same type actually teaches differently. Reconcile disagreements before training. Sample review does not validate all rows.
- Separately have fluent listeners check the actual English and Tamil recordings, including the retry controls. This dataset contains language codes and English feature names only.

## Reproducibility and limitations

Run python evaluation/check_selector.py from the repository root. The builder regenerates the checked-in files and replaces the blank worksheet. Families group an error and history profile across candidate inventories and languages. Error categories recur across splits. These splits measure new combinations, not new patients or entirely unseen error types. The examples use 30 error categories and six history profiles. The 1800 rows include paired language contexts and inventory variations. HELP frequency differs across splits. Test labels have been used for automated validation and a baseline comparison. Reserve a new independent set for any claims beyond this synthetic task.

Only train.jsonl is a candidate for private instruction training using prompt and completion. Keep dev and test external. First-unused agreement with proposed labels on test was 186/300. This simple baseline uses input order, unlike the production registry which favors retry clips. A deterministic strategy lookup can reproduce these labels by design. No evidence yet favors a trained model. Never let generated output override a server check or change treatment.

The first account has 1250 sponsor credits reported by its owner. No paid overage or second account use. Verify a covered quote or enforceable sponsor-only limit before launching a single iteration. No data uploaded.

## December 15 review
A separate Codex agent reviewed the 30 sampled rows without the proposed labels. Family names supplied clues. Agreement was 29/30. No human review is implied. On row 15 the reviewer chose HELP because no corner cue was available. We retain v1 for the fictional policy because the outline distinguishes circle from triangle in either direction. Row 5 treats empty selection as a control issue, though counting is also plausible. Neither rationale establishes patient intent. Resolve these assumptions with a human before relying on the taxonomy.

Run python evaluation/check_adaption.py DATASET_UUID to compare original and transformed pairs with the training set after processing. Only use columns with an exact match. This check ignores ordering but preserves duplicates and exact strings. No job is launched.
Run python evaluation/score_selector.py predictions.jsonl --split dev with one object per row containing prompt_sha256 (lowercase SHA256 of the exact UTF-8 prompt) and output (raw answer string). Incomplete or duplicate predictions fail. Compare agreement and unsafe answers separately. The first-unused development baseline matched 192/300 with 36 missed HELP labels. These are synthetic comparisons only.

### Offline comparison
Run `python evaluation/compare_selector.py --export .local/dev-requests.jsonl` to create a new label-free prompt file. Keep it outside training. Collect raw answers from both models on exactly those prompts using the hash and output format above. Run `python evaluation/compare_selector.py --base base.jsonl --tuned tuned.jsonl`. Use --split test only with fresh predictions for that split. Counts are broken down by topic and language. Static tries only the first candidate. First-unused skips used candidates. Both stop at three failures. Neither has the typed strategy metadata used by the label generator. Results do not enable any provider.
