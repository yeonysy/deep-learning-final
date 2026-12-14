# ADMET-AI candidate screening

- Model: ADMET-AI 2.0.1 (local Python package; Chemprop ensemble)
- Input: `100` entries from `activity.csv` joined to representative structures in `audit.csv`.
- Selection: top 100 by `predicted_pIC50` descending (ties by ChEMBL ID ascending); rank is recorded in `admet.csv`.
- Output: `admet.csv`; only the four requested endpoint outputs are retained.
- Scores: individual positive-class probabilities, unitless in [0, 1]. The endpoint scores are kept separately and are never summed.
- Cutoff: probability >= 0.50 is the screening classification rule used here. This is a transparent default probability cutoff, not a clinically validated safety boundary.

| Output column | ADMET-AI column | Positive class means | >= 0.50 interpretation |
|---|---|---|---|
| `hERG_probability` | `hERG` | hERG channel blocker | `potential_hazard` |
| `AMES_probability` | `AMES` | Ames mutagenicity | `potential_hazard` |
| `DILI_probability` | `DILI` | drug-induced liver injury | `potential_hazard` |
| `BBB_Martins_probability` | `BBB_Martins` | blood-brain barrier penetration | `penetration_predicted` (distribution/exposure property, not toxicity) |

The local ADMET-AI output also contains many other properties; they were inspected but omitted from this focused table. These predictions are model-based prioritization signals and do not establish experimental safety, toxicity, or brain exposure. No composite score or cross-endpoint score addition was calculated.
