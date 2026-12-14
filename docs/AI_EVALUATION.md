# AI integration and evaluation plan

Owner C. No data/model/results exist yet. Consult current official SDK documentation at implementation time; this file specifies behavior, not SDK syntax.

## Meaningful sponsor contributions

| Service | Bounded job | Why it helps | Safe fallback / evidence |
|---|---|---|---|
| Gemini | Extract nullable structured prescription fields with source evidence | Reduces reviewer re-entry while preserving verification | Manual draft; field-level match/omission and unsafe completion counts on fictional gold cases |
| ElevenLabs | Render reviewed Tamil scripts into candidate audio assets | Reusable regional voice alongside wordless guidance | Reviewed prerecorded assets; fluent review and pronunciation defects logged |
| Adaption | Fine-tune selection of reviewed communication variants | Tests whether error-history mapping can outperform a fixed policy within a narrow output space | Deterministic rules; base vs tuned vs rules on held-out scenarios |

Structured output does not imply clinically correct extraction. Speech generation is not translation validation. Model-selected variants must pass the same whitelist and version checks as rules.

## Selector experiment

Inputs: dimension (package/quantity/time), current attempt/error, previous variant IDs, bounded response history, language and allowed candidate IDs. Exclude patient names, medicine recommendations and unneeded clinical details. Output exactly one allowed variant ID or HELP. Rule baseline selects dimension-specific approved variants and escalates after two retries.

Begin with an independently reviewed small taxonomy and rule baseline. Expand only distinct meaningful scenario families; do not manufacture arbitrary labels just to meet a row count. Include ambiguous histories where HELP or several equivalent explanations are acceptable. Track annotator disagreement; use acceptable-label sets where needed.

Proposed dataset: 1,800 examples, 1,200 train / 300 development / 300 untouched test, split by scenario family **before** paraphrase/augmentation. Keep test external to tuning and record provider-internal splits to avoid leaking it into AutoScientist. More rows do not replace label quality. Have someone other than the dataset generator review a subset and author independent difficult cases.

Adaption documentation checked 13 December lists a 1,000 effective-row minimum for small instruction/SFT models; alignment requires 12,000 preference pairs. Prefer a supported small instruction model such as Llama 3.2 3B if account/runtime access permits. Verify processed rows, chosen method, serving access, credits and run limits before launching. Do not assume recommended 20,000 rows is a hard minimum or promise a training completion time. [Adaption model/row requirements](https://docs.adaptionlabs.ai/autoscientist/supported-models/)

Launch at most one well-formed initial experiment once rules and label checks pass; diagnose before another paid/credit-consuming run. Use only authorized credits and an explicit cost cap recorded by the developer. No overage purchase is assumed.

## Compare and decide

| Measurement | Definition | Interpretation |
|---|---|---|
| Selector agreement | Correct allowed label / labeled held-out cases; macro-F1 for single-label subset | Agreement with authored policy, not patient understanding |
| Raw invalid output | Invalid/missing/disallowed outputs / all model calls | Provider reliability; include failures rather than dropping them |
| Post-validator unsafe release | Invalid outputs accepted downstream / all challenge cases | Must be zero in enumerated suite; not a real-world safety guarantee |
| Latency/cost | p50/p95 over stated N calls, tokens/credits, timeouts included | Operational comparison; report environment and sample size |
| Fresh-task success | Correct fresh matched tasks / attempted fresh tasks | Limited observed understanding on mock task |
| Recovery | Initially incorrect participants/tasks later correct on fresh check / initially incorrect participants/tasks | State unit and denominator; repeated trials are not independent people |
| Help/time | Help requests, unresolved dimensions and completion duration | Usability, not adherence or clinical outcome |

Compare static approved explanation, error-specific rules, base model and tuned model. Deploy tuned only if all boundary tests pass, held-out agreement is no worse than rules on critical slices, and it offers a measured useful benefit (quality, latency or cost). If inconclusive, keep rules and present the experiment honestly. No fixed improvement percentage is promised.

If authorized to run a small consenting adult usability test, use fictional props, no medicine ingestion/personal health records, counterbalanced matched tasks and disclose sample demographics/limitations. Test preferences separately from actual task correctness. Do not claim target-population effectiveness from developers playing patients. Delayed recall is optional with its delay recorded. No recruitment/contact is authorized merely by this plan.

Store run metadata: commit, dataset/hash/family split, model/version, prompt/policy hash, training job ID, actual counts, latency settings, failures, metrics and deployment decision. Never store provider keys. The presentation may show these actual artifacts; an intended target is labeled proposed.

## Sponsor training handoff
The account owner reports 1,250 sponsor credits on the current account. Keep other accounts in reserve. No paid overage authorized. Confirm the full run is covered before launch. No credits spent in this step.
Use evaluation/selector_review.csv as the column template. Keep these 21 authored cases in dev. Add independently reviewed fictional families with split train or test, reviewer alias and rationale. Separate equivalent evaluation labels with | and give each training row a single reviewed target. Run python evaluation/selector_export.py reviewed.csv .local/new-split to validate and export. Only train.jsonl is for training. Never upload dev or test. The exporter does not launch a job or verify human identities.
