from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent

def read(name):
    frame = pd.read_csv(ROOT / name)
    print(name, frame.shape, frame.columns.tolist())
    return frame

activity = read('activity.csv')
admet = read('admet.csv')
audit = read('audit.csv')
sol = read('solubility.csv')

required = {
    'activity': {'chembl_id', 'predicted_pIC50'},
    'admet': {'chembl_id', 'hERG_probability', 'hERG_risk', 'AMES_probability',
              'AMES_mutagenicity_risk', 'DILI_probability', 'DILI_risk',
              'BBB_Martins_probability', 'BBB_penetration_predicted'},
    'audit': {'chembl_id', 'smiles', 'ro5_violation_count'},
    'solubility': {'chembl_id', 'predicted_logS', 'decision'},
}
for label, df, expected in [('activity',activity,required['activity']),
                            ('admet',admet,required['admet']),
                            ('audit',audit,required['audit']),
                            ('solubility',sol,required['solubility'])]:
    missing = expected - set(df.columns)
    if missing:
        raise ValueError(f'{label} missing required columns {sorted(missing)}')

# Use only the audited representative structures and IDs present in both
# activity and ADMET. Left-most activity/admet join is effectively the ADMET
# candidate set, since ADMET was run only on the top 100 activity IDs.
admet_fields = ['chembl_id','hERG_probability','hERG_risk','AMES_probability',
                'AMES_mutagenicity_risk','DILI_probability','DILI_risk',
                'BBB_Martins_probability','BBB_penetration_predicted']
base = activity.merge(admet[admet_fields], on='chembl_id', how='inner', validate='one_to_one')
base = base.merge(audit.loc[audit['status'].eq('representative'),
                            ['chembl_id','smiles','ro5_violation_count']],
                  on='chembl_id', how='left', validate='one_to_one')
base = base.merge(sol[['chembl_id','predicted_logS','decision']],
                  on='chembl_id', how='left', validate='one_to_one')

if len(base) != len(admet):
    raise ValueError(f'Expected all ADMET rows matched to activity, got {len(base)} / {len(admet)}')
if base[['smiles','ro5_violation_count','decision']].isna().any().any():
    raise ValueError('Missing SMILES, Ro5 violation count, or solubility decision in joined rows')

toxicity_flags = ['hERG_risk','AMES_mutagenicity_risk','DILI_risk']
base['ADMET_risk_flag_count'] = sum(base[c].eq('potential_hazard').astype(int) for c in toxicity_flags)
base['risk_free'] = base['ADMET_risk_flag_count'].eq(0)
base['rank'] = pd.NA
eligible = base.loc[base['risk_free']].sort_values(
    ['predicted_pIC50','chembl_id'], ascending=[False,True]).index
base.loc[eligible, 'rank'] = range(1, len(eligible)+1)
base['note'] = '예측값이며 실험 확정값 아님, 도킹 미수행'
base = base.sort_values(['risk_free','rank','predicted_pIC50','chembl_id'],
                        ascending=[False,True,False,True], na_position='last')

# Keep each endpoint's probability and interpretation separate; do not make
# any composite score from pIC50, logS, or ADMET endpoint probabilities.
out = pd.DataFrame({
    'ID': base['chembl_id'],
    'SMILES': base['smiles'],
    '예측 pIC50': base['predicted_pIC50'],
    'Ro5 위반 수': base['ro5_violation_count'],
    '예측 logS': base['predicted_logS'],
    '용해도 판정': base['decision'],
    'hERG 확률': base['hERG_probability'],
    'hERG 위험 플래그': base['hERG_risk'],
    'AMES 확률': base['AMES_probability'],
    'AMES 위험 플래그': base['AMES_mutagenicity_risk'],
    'DILI 확률': base['DILI_probability'],
    'DILI 위험 플래그': base['DILI_risk'],
    'BBB 침투 확률': base['BBB_Martins_probability'],
    'BBB 침투 예측': base['BBB_penetration_predicted'],
    'ADMET 위험 플래그 수': base['ADMET_risk_flag_count'],
    '순위': base['rank'],
    '한계 note': base['note'],
})
out.to_csv(ROOT / 'final_candidates.csv', index=False, encoding='utf-8-sig')

limitations = '''# Limitations and ranking rule

- Docking was not performed. The `gnina/gnina` Docker image was not available locally. Pulling it failed because Docker Desktop could not resolve Docker Registry/CDN hosts and reported that no HTTPS proxy was configured. No docking affinity, CNN pose score, or redocking RMSD is used in this file.
- `final_candidates.csv` contains the ID intersection of `activity.csv` and `admet.csv` (ADMET-AI was run on the activity-ranked top 100 only), joined to the representative SMILES and Ro5 count in `audit.csv` and the predicted logS/decision in `solubility.csv`.
- Ranking rule: first exclude candidates with any of the three toxicity flags `hERG_risk`, `AMES_mutagenicity_risk`, or `DILI_risk` equal to `potential_hazard`; assign rank to remaining candidates by predicted pIC50 descending, with ChEMBL ID ascending as tie-breaker. Candidates with any toxicity risk flag retain their individual endpoint values and flags but have a blank rank. BBB penetration is reported separately and is not treated as a toxicity flag.
- The hERG, AMES, and DILI probabilities use the previously documented 0.50 screening threshold; probability values and predicted pIC50/logS are retained on their own scales. No cross-scale values are added or collapsed into a composite score.
- Every candidate row carries the note: `예측값이며 실험 확정값 아님, 도킹 미수행`. Model predictions are prioritization outputs and require experimental confirmation.
'''
(ROOT / 'limitations.md').write_text(limitations, encoding='utf-8')
print('final rows:', len(out), 'risk-free ranked:', int(base['risk_free'].sum()),
      'risk-flagged (unranked):', int((~base['risk_free']).sum()))
print(out.head(8).to_string(index=False))
