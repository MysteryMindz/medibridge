# Evidence and product decisions

Updated 13 December 2026. Reuses the original winning plan and adaptive research notes; targeted additional verification, not an exhaustive novelty search. Sources describe external studies/products, not MediBridge performance.

## What to build differently

1. **Check constructive performance rather than preference.** A 30-person crossover pilot found no significant improvement in correctly filling a pillbox with pictograms despite participant preference for them. Our response is a fresh constructive show-me task and correctness measurement, not a claim that pictograms always work. [Leong et al., PMID 29095743](https://pubmed.ncbi.nlm.nih.gov/29095743/)
2. **Explain differently after errors.** AHRQ recommends show-me and re-explanation when understanding is incomplete. This supports an error-specific approved explanation library, while leaving our digital adaptation unvalidated. [AHRQ Teach-Back Tool 5](https://www.ahrq.gov/health-literacy/improve/precautions/tool5.html)
3. **Re-teach professionally approved changes.** Medication education includes new medicines and dose/frequency changes. We extend immutable versions into changed-dimension rechecks; prioritizing this over camera similarity is our engineering judgment. [AHRQ RED Toolkit](https://www.ahrq.gov/patient-safety/settings/hospital/red/toolkit/redtool3a.html)
4. **Make failure handling inspectable.** Add a small reviewer timeline connecting source correction, approval, observed error, selected variant and rejected stale tag. This is a proposed demonstrable integration feature, not proven novel or clinical evidence.
5. **Reduce AI latency at the patient interface.** Reviewed scripts and approved asset manifests can be cached; the model selects IDs rather than generating dosing guidance. This is an implementation choice, not a validated treatment method.

## Prior art and limits

| Reference | Established description | Consequence |
|---|---|---|
| [ScripTalk / ScriptAbility](https://www.envisionamerica.com/scriptability-solutions) | Pharmacy-provided spoken/accessibility labels | Talking medicine labels alone are not novel |
| [PicPill](https://devpost.com/software/picpill) | Self-described prescription/pictogram hackathon project | Scan-to-picture is not a credible world-first claim |
| [Medisafe caregiver guide](https://help-center.medisafe.com/en/articles/11793638-caregiver-guide-how-to-use-medisafe-to-manage-a-family-member-s-medications) | Caregiver medication tracking features | Dashboard is supporting functionality |
| [Pictogram comprehension, PMID 28043712](https://pubmed.ncbi.nlm.nih.gov/28043712/) | Documents comprehension/false-confidence limitations | Validate icons; audio and actual tasks matter |
| [Indian cataract study, PMID 21784215](https://pubmed.ncbi.nlm.nih.gov/21784215/) | Pictogram education studied in a specific Indian setting | Contextual support, not MediBridge outcome evidence |
| [Teach-back trial, PMID 26617669](https://pubmed.ncbi.nlm.nih.gov/26617669/) | Human teach-back comprehension study | Does not validate an automated selector |

Public pages do not establish what a competitor lacks. We cannot know what other teams are building. Position the integrated live workflow and evidence, not exclusivity. No additional clinical statistics are needed for this engineering plan.

## Implementation references

- [Adaption supported models and row requirements](https://docs.adaptionlabs.ai/autoscientist/supported-models/) — verified this session; runtime/account availability still controls.
- [Adaption running AutoScientist](https://docs.adaptionlabs.ai/autoscientist/running-autoscientist/) — check before launch.
- [Gemini structured output](https://ai.google.dev/gemini-api/docs/structured-output) — schema validation does not establish truth.
- [ElevenLabs models](https://elevenlabs.io/docs/overview/models) — verify Tamil/voice/account support before integration.
- [Synthetic-data limitations](https://www.gov.uk/government/publications/ai-insights/ai-insights-synthetic-data-html) — label agreement is not real-user benefit.

## Local source lineage

- Official `Unscripted_2026_Track_Brief.pdf`, pages 2/4/7/8, re-read this session: event/team/track/sponsor/submission requirements.
- `WINNING_PLAN.md`, v0.2, 11 December: review gate, scope, enrolled association, evidence boundaries.
- `MediBridge_Adaptive_Build_Plan_v2.0.md`: modular monolith, adaptive backlog and agent coordination.
- `MediBridge_Adaptive_Research_Notes.md`: constructive tasks, independent evaluation, approved-change re-teaching.
- `MediBridge_Submission_v0.4.pptx`: preserve submitted commitments and template for final deck updates; not modified by this planning task.

Research stop rule: revisit only a specific disputed decision, SDK implementation issue or organizer requirement. Do not spend the build repeatedly researching the whole product.
