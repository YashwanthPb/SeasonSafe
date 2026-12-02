"""Shift-share decomposition of a frozen cutoff's workload error (replication_spec.json, "decomposition").

For a fixed scorer and frozen cutoff tau, the selected share in month m is
    r_m = sum_g w_{m,g} q_{m,g}
with w the share of group g and q the share of group g at or above tau. Relative to a reference month:
    r_m - r_ref = mix + within
    mix    = sum_g (w_m - w_ref)(q_m + q_ref)/2      (change in who arrives)
    within = sum_g (q_m - q_ref)(w_m + w_ref)/2      (change in scores inside a group)
A group absent in one month takes the other month's q, so its whole contribution counts as mix.
If the groups are the model's full feature cells, `within` is exactly 0: workload drift is pure covariate
shift. Coarse, monitorable groups show how much of it a manager could see from the arrival mix alone.

UCI part is POST-HOC. Usage: python decomposition.py --csv results/primary/source_dataset.csv --output results/decomposition
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

import experiment as ex
import extended_analysis as ea
import frozen_spec_evaluation as fse
import online_queue as oq

POST_HOC = 'post-hoc (UCI results seen before this analysis was designed)'


def shift_share(groups_ref, sel_ref, groups_m, sel_m):
    """Return r_ref, r_m, mix, within for one grouping. groups_* are label arrays, sel_* boolean."""
    a = pd.DataFrame({'g': np.asarray(groups_ref, str), 's': np.asarray(sel_ref, bool)})
    b = pd.DataFrame({'g': np.asarray(groups_m, str), 's': np.asarray(sel_m, bool)})
    ga, gb = a.groupby('g').s.agg(['size', 'mean']), b.groupby('g').s.agg(['size', 'mean'])
    idx = ga.index.union(gb.index)
    w0 = (ga['size'] / len(a)).reindex(idx, fill_value=0.0)
    w1 = (gb['size'] / len(b)).reindex(idx, fill_value=0.0)
    q0, q1 = ga['mean'].reindex(idx), gb['mean'].reindex(idx)
    q0, q1 = q0.fillna(q1), q1.fillna(q0)
    mix = float(((w1 - w0) * (q1 + q0) / 2).sum())
    within = float(((q1 - q0) * (w1 + w0) / 2).sum())
    r0, r1 = float(a.s.mean()), float(b.s.mean())
    assert np.isclose(r1 - r0, mix + within, atol=1e-12), (r1 - r0, mix, within)
    return {'r_ref': r0, 'r_month': r1, 'change': r1 - r0, 'mix': mix, 'within': within,
            'mix_share_of_change': mix / (r1 - r0) if r1 != r0 else np.nan, 'groups': len(idx),
            # label-free forecast r_ref + mix (needs only this month's group mix) vs assuming no change
            'abs_error_no_change': abs(r1 - r0), 'abs_error_mix_forecast': abs(within)}


def cell_key(df, cols):
    return df[cols].astype(str).agg('|'.join, axis=1).to_numpy()


def uci(raw):
    df, split, _ = ex.prepare(raw)
    train, val, test = split['train'], split['validation'], split['test']
    rows = []
    # Locked boosting model, October cutoff
    primary = ea.fit_primary(train)
    s_ref = primary.predict_proba(val[ex.CONTEXT])[:, 1]
    tau = oq.kth_cutoff(s_ref)
    groupings = {'VisitorType': ['VisitorType'], 'TrafficType': ['TrafficType'],
                 'VisitorType x TrafficType': ['VisitorType', 'TrafficType'],
                 'all model features (cell)': ex.CONTEXT}
    for m in ['Nov', 'Dec']:
        part = test[test.Month == m]
        s = primary.predict_proba(part[ex.CONTEXT])[:, 1]
        for gname, cols in groupings.items():
            rows.append({'dataset': 'UCI', 'model': 'locked hist_boost (8 features)', 'month': m, 'reference': 'Oct',
                         'grouping': gname, **shift_share(cell_key(val, cols), s_ref >= tau, cell_key(part, cols), s >= tau)})
    # frozen-v1 logistic model, previous-month cutoff
    groupings['all model features (cell)'] = fse.FEATS
    for test_m, cut_m, train_ms in fse.origins(df):
        tr, cdf, te = df[df.Month.isin(train_ms)], df[df.Month == cut_m], df[df.Month == test_m]
        model = fse.fit(tr)
        sc, st = model.predict_proba(cdf[fse.FEATS])[:, 1], model.predict_proba(te[fse.FEATS])[:, 1]
        t = oq.kth_cutoff(sc)
        for gname, cols in groupings.items():
            rows.append({'dataset': 'UCI', 'model': 'frozen-v1 logistic (6 features)', 'month': test_m, 'reference': cut_m,
                         'grouping': gname, **shift_share(cell_key(cdf, cols), sc >= t, cell_key(te, cols), st >= t)})
    out = pd.DataFrame(rows)
    out.insert(0, 'analysis_status', POST_HOC)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--csv', default='results/primary/source_dataset.csv')
    ap.add_argument('--output', default='results/decomposition')
    a = ap.parse_args()
    out = Path(a.output); out.mkdir(parents=True, exist_ok=True)
    data, _ = ex.load_data(a.csv)
    res = uci(data)
    res.to_csv(out / 'uci_shift_share.csv', index=False)
    print(res.drop(columns='analysis_status').round(4).to_string())
