---
name: screening-report
description: Create an evidence-based HR+ breast cancer ESR1 (CHEMBL206, UniProt P03372) virtual-screening report from this project's recorded results.
---

# Screening report workflow

Run from the project root (`Desktop/20250533`). All paths in this skill and in the report are relative to that root.

## Cover

Start the report with a cover page containing exactly these two one-line fields:

- **Name:** HR+ Breast Cancer — ESR1 (CHEMBL206; UniProt P03372) Virtual Screening
- **Description:** Evidence-based summary of the project's recorded ESR1 virtual-screening results and limitations.

Keep the cover concise; put the conclusion at the beginning of the report body, immediately after the cover.

## Mandatory count gate

Before drafting or modifying a report:

1. Confirm `experiment/audit.csv` and `experiment/counts.csv` exist and are readable. If either is missing or unreadable, stop and report its relative path.
2. Count data rows in `experiment/audit.csv` where `status` is exactly `representative` (exclude the header).
3. Read the `count` field from the final data row of `experiment/counts.csv` (exclude the header).
4. Compare the two values. If they differ, do not write or update the report. Report both observed values and identify `experiment/audit.csv` and `experiment/counts.csv` as the files to reconcile. Do not silently repair either file or reinterpret a stage count.

## Input and evidence gates

- Use only values, counts, structures, and outcomes present in files that exist in this project. Never fill gaps with remembered, expected, inferred, or externally retrieved result values.
- Before relying on a result, verify its source file exists and is readable. If a result needed for the requested report is missing, stop, name its relative path, and do not write a partial report.
- `experiment/docking.csv` is the sole optional-results exception: if it is absent, report docking status as `not_run` and provide no docking score, pose score, or docking-derived ranking. Read `experiment/limitations.md` for the recorded reason. If `docking.csv` exists, report its recorded `status`, `failure_reason`, and any scores only for rows with actual numeric results. A `not_run` row or blank score is not a score; do not substitute zero.
- Read `experiment/limitations.md` and `experiment/target.md`. For disease and target rationale, cite only URLs explicitly listed in `experiment/target.md`; do not add other sources or URLs. Preserve relevant caveats in that file, including the distinction between the ESR1 construct and canonical sequence where applicable.
- Include actual relative input paths in a methods/provenance section. Do not list a path as used unless its file was present and read.

## Report content

- Lead with the main conclusion, bounded by the available evidence. Label every substantive claim with a supporting table or figure derived from actual project result files, and refer to that table or figure in the text. Do not make illustrative or synthetic values look like results.
- Include candidate-level exclusions from `experiment/audit.csv`, with candidate IDs and each recorded exclusion reason. Include recorded failures from relevant result files or logs. If no failure record exists, say it was not recorded; do not assert an unverified zero.
- State limitations explicitly. Describe model outputs as predictions, not experimental confirmation. Do not imply docking evidence when docking was not run.
- Report counts only from observed rows or recorded count fields. Distinguish input, representative, retained, excluded, failed, and not-run populations only where the files support those categories.
- Keep pIC50, logS, ADMET probabilities, docking affinity, and CNN pose scores on their own scales. Do not combine them into a composite score. If describing an existing ranking, quote its exact rule, units, direction, cutoff, and tie-breaker from the recorded project method.
- Preserve source identifiers and join candidate records deterministically by ID. Do not infer missing values or reasons.

## Project-relative data and code paths

Use these project-relative paths as the discovery map; verify existence and inspect the actual files before relying on them.

Data and recorded results:

- `vs_project/data/esr1_ic50.csv` — local ESR1 IC50 source data.
- `experiment/audit.csv` — candidate SMILES, status, Ro5 violation count, scaffold, and exclusion reason.
- `experiment/counts.csv` — stage counts; the final data row is used by the mandatory count gate.
- `experiment/activity.csv` — recorded predicted pIC50 values by ChEMBL ID.
- `experiment/solubility.csv` — recorded predicted logS and solubility decision.
- `experiment/admet.csv` — recorded ADMET endpoint probabilities and flags.
- `experiment/final_candidates.csv` — joined candidate table, if present and current; verify its inputs and recorded metadata before using it.
- `experiment/docking.csv` — optional docking manifest/results; absent means `not_run` as specified above.
- `experiment/limitations.md` — recorded workflow limitations and ranking rule.
- `experiment/target.md` — project target rationale and the only allowed URL source for disease/target evidence.
- `report/final.docx` and `report/final.pdf` — report outputs when those formats are requested.

Code and model artifacts:

- `experiment/screen_audit.py` — candidate screening and audit workflow.
- `experiment/train_activity_model.py` — ESR1 activity model training/evaluation workflow.
- `experiment/run_admet_ai.py` — ADMET-AI prediction workflow.
- `experiment/build_final_candidates.py` — candidate table assembly and ranking workflow.
- `experiment/reconcile_counts.py` — count reconciliation utility; do not run it to bypass the count gate.
- `experiment/prepare_docking_inputs.py` — docking input preparation only; it does not perform docking.
- `experiment/cleanup_docking_work.py` — docking work cleanup utility; do not treat it as a results source.
- `experiment/esr1_morgan_rf.joblib` and `experiment/solubility_mlp.joblib` — model artifacts, not proof that predictions were generated.

List the actual relative data and results paths used in the report. Code and model paths may be listed as provenance only after verifying that they exist; their presence alone does not establish that a computation ran.
