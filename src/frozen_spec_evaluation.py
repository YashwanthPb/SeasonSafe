"""Evaluate the frozen revised specification (specs/revised_spec.json, frozen-v1).

Rolling-origin backtest: for each test month Jul..Dec, train on all earlier months except the previous
one, set cutoffs from the previous month's SCORES (no labels), and run the online policies of
online_queue.py in simulated arrival windows. Uncertainty is propagated in four layers (arrival order,
cutoff-month sample, training sample with refit, test-month sample). The new-visitor rule runs through
the same policies on the same simulated arrivals and samples.

This is a frozen-specification backtest on months that were already inspected, NOT a blind test.
`--new-period FILE` applies the identical specification to a later month (train on all history except
its last month, cutoff from the last month) for when such data exists.

Usage:
  python frozen_spec_evaluation.py --csv results/primary/source_dataset.csv --output results/frozen_spec
  python frozen_spec_evaluation.py --csv results/primary/source_dataset.csv --new-period jan.csv --days 31 --output results/new_period
"""
from pathlib import Path
import argparse, json
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss

import experiment as ex
import online_queue as oq

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / 'specs' / 'revised_spec.json').read_text(encoding='utf-8'))
FEATS = SPEC['features']
LAYERS = ['A_arrival', 'B_plus_cutoff', 'C_plus_training', 'D_plus_test_sample']
STATUS = 'frozen-v1 rolling-origin backtest (spec committed before results; months previously inspected)'


def fit(train):
    m = SPEC['model']
    pipe = ex.make_model('logistic', FEATS)
    pipe.set_params(model__C=m['C'], model__max_iter=m['max_iter'], model__random_state=m['seed'])
    return pipe.fit(train[FEATS], train.Revenue)


def boot(df, rng, need_both_classes=False):
    for _ in range(100):
        b = df.iloc[rng.integers(0, len(df), len(df))]
        if not need_both_classes or b.Revenue.nunique() == 2:
            return b
    raise RuntimeError('Could not draw a bootstrap sample with both classes.')


def origins(df):
    """(test month, cutoff month, training months) per the frozen rolling-origin rule."""
    order = [m for m in SPEC['rolling_origin']['available_months_in_order'] if m in set(df.Month)]
    out = []
    for i, m in enumerate(order):
        if m in SPEC['rolling_origin']['test_months'] and i >= 4:
            out.append((m, order[i - 1], order[:i - 1]))
    return out


def evaluate_origin(train, cut_df, test, n_days, rng, repeats, label, layers=LAYERS):
    rows = []
    base_model = fit(train)
    has_y = 'Revenue' in test and test.Revenue.notna().all()
    for layer in layers:
        li = LAYERS.index(layer)
        for r in range(repeats):
            model = fit(boot(train, rng, True)) if li >= 2 else base_model
            cdf = boot(cut_df, rng) if li >= 1 else cut_df
            te = boot(test, rng) if li >= 3 else test
            y = te.Revenue.to_numpy() if has_y else np.zeros(len(te), int)
            cap = oq.daily_capacity(int(np.floor(len(te) * oq.BUDGET)), n_days)
            day, order = oq.arrival_schedule(te.Weekend.to_numpy(), n_days, rng)
            scorers = [('model', model.predict_proba(te[FEATS])[:, 1], oq.kth_cutoff(model.predict_proba(cdf[FEATS])[:, 1])),
                       ('rule', oq.rule_scores(te.VisitorType, rng), oq.kth_cutoff(oq.rule_scores(cdf.VisitorType, rng)))]
            for scorer, s, cut in scorers:
                for pol, mask in oq.run_policies(s, day, order, cap, cut, rng).items():
                    res = oq.score_mask(y, day, cap, mask)
                    if not has_y:
                        res['buyers'], res['precision'] = np.nan, np.nan
                    rows.append({'month': label, 'layer': layer, 'replicate': r, 'scorer': scorer, 'policy': pol,
                                 'online_feasible': oq.ONLINE_FEASIBLE[pol], **res})
    return pd.DataFrame(rows), base_model


def ranking_metrics(model, test, rng, label):
    y = test.Revenue.to_numpy()
    out = []
    for scorer, s in [('model', model.predict_proba(test[FEATS])[:, 1]), ('rule', oq.rule_scores(test.VisitorType, rng))]:
        out.append({'month': label, 'scorer': scorer, 'n': len(y), 'purchase_rate': float(y.mean()),
                    'average_precision': float(average_precision_score(y, s)), 'roc_auc': float(roc_auc_score(y, s)),
                    'brier': float(brier_score_loss(y, s)) if scorer == 'model' else np.nan,
                    'mean_score': float(s.mean()) if scorer == 'model' else np.nan})
    return out


def pooled_precision_difference(reps, layer='D_plus_test_sample', policy='end_of_day_top_k'):
    d = reps[(reps.layer == layer) & (reps.policy == policy)]
    g = d.groupby(['replicate', 'scorer'])[['buyers', 'selected']].sum()
    p = (g.buyers / g.selected).unstack('scorer')
    diff = p['model'] - p['rule']
    return {'policy': policy, 'layer': layer, 'months': sorted(d.month.unique()),
            'model_precision_median': float(p['model'].median()), 'rule_precision_median': float(p['rule'].median()),
            'diff_median': float(diff.median()), 'diff_p2_5': float(diff.quantile(.025)),
            'diff_p97_5': float(diff.quantile(.975)), 'share_model_better': float((diff > 0).mean())}


def hypotheses(summ, pooled):
    m = summ[summ.scorer == 'model']
    a = m[(m.layer == 'A_arrival') & (m.policy == 'fixed_cutoff_uncapped')].set_index('month')
    miss = (a.fill_median - 1).abs() > .05
    c = m[(m.layer == 'C_plus_training') & (m.policy == 'end_of_day_top_k')].set_index('month')
    h2 = bool((c.overflow_sessions_p97_5 == 0).all() and (c.fill_p2_5 >= .95).all())
    lo, hi = pooled['diff_p2_5'], pooled['diff_p97_5']
    return {
        'H1': {'rule': SPEC['hypotheses']['H1'], 'months_missing_by_more_than_5pct': int(miss.sum()),
               'fill_median_by_month': a.fill_median.round(4).to_dict(), 'supported': bool(miss.sum() >= 4)},
        'H2': {'rule': SPEC['hypotheses']['H2'], 'fill_p2_5_by_month': c.fill_p2_5.round(4).to_dict(),
               'max_overflow_p97_5': int(c.overflow_sessions_p97_5.max()), 'supported': h2},
        'H3': {'rule': SPEC['hypotheses']['H3'], **pooled,
               'verdict': 'model better' if lo > 0 else 'model worse' if hi < 0 else 'no difference established'}}


def run(raw, output_dir='results/frozen_spec', repeats=None, quick=False):
    repeats = repeats or SPEC['replicates']['rolling_origin_per_layer_per_month']
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    df, _, _ = ex.prepare(raw)
    rng = np.random.default_rng(SPEC['model']['seed'])
    reps, ranks, orig = [], [], []
    for test_m, cut_m, train_ms in origins(df):
        train, cdf, test = df[df.Month.isin(train_ms)], df[df.Month == cut_m], df[df.Month == test_m]
        orig.append({'test_month': test_m, 'cutoff_month': cut_m, 'training_months': ','.join(train_ms),
                     'n_train': len(train), 'n_cutoff': len(cdf), 'n_test': len(test),
                     'budget': int(np.floor(len(test) * oq.BUDGET)), 'calendar_days': SPEC['calendar_days'][test_m]})
        r, model = evaluate_origin(train, cdf, test, SPEC['calendar_days'][test_m], rng, repeats, test_m)
        reps.append(r)
        ranks += ranking_metrics(model, test, rng, test_m)
        print(f'{test_m}: done')
    reps = pd.concat(reps, ignore_index=True)
    summ = oq.summarise(reps, ['month', 'layer', 'scorer', 'policy'])
    diff = oq.paired_difference(reps, ['month', 'layer', 'policy'])
    pooled = pooled_precision_difference(reps)
    hyp = hypotheses(summ, pooled)
    for d in (reps, summ, diff):
        d.insert(0, 'analysis_status', STATUS)
    reps.to_csv(out / 'replicates.csv.gz', index=False)
    summ.to_csv(out / 'policy_summary.csv', index=False)
    diff.to_csv(out / 'model_minus_rule_precision.csv', index=False)
    pd.DataFrame(orig).to_csv(out / 'origins.csv', index=False)
    pd.DataFrame(ranks).to_csv(out / 'ranking_metrics.csv', index=False)
    (out / 'hypotheses.json').write_text(json.dumps({'spec_version': SPEC['spec_version'], 'status': STATUS,
                                                     'replicates_per_layer_per_month': repeats, 'quick': quick,
                                                     **hyp}, indent=2), encoding='utf-8')
    print('Frozen-spec outputs:', out.resolve())
    return reps, summ, hyp


def _clean_new(raw):
    df = raw.copy()
    for c in ['Weekend', 'Revenue']:
        if c in df:
            df[c] = df[c].astype(str).str.strip().str.lower().map({'true': 1, 'false': 0, '1': 1, '0': 0})
    missing = set(FEATS) - set(df.columns)
    if missing or df.Weekend.isna().any():
        raise ValueError(f'New-period file lacks required columns or has invalid Weekend: {missing}')
    for c in FEATS:
        df[c] = df[c].fillna('Unknown').astype(str)
    return df


def evaluate_new_period(history_raw, new_raw, n_days, output_dir='results/new_period', repeats=None):
    """Frozen spec on a genuinely later month: train = history minus its last month; cutoff = last month."""
    repeats = repeats or SPEC['replicates']['rolling_origin_per_layer_per_month']
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    df, _, _ = ex.prepare(history_raw)
    last = df._month.max()
    train, cdf, test = df[df._month < last], df[df._month == last], _clean_new(new_raw)
    rng = np.random.default_rng(SPEC['model']['seed'])
    reps, _ = evaluate_origin(train, cdf, test, n_days, rng, repeats, 'new_period')
    summ = oq.summarise(reps, ['month', 'layer', 'scorer', 'policy'])
    summ.insert(0, 'analysis_status', 'frozen-v1 applied to a new period')
    summ.to_csv(out / 'policy_summary.csv', index=False)
    print('New-period outputs:', out.resolve())
    return summ


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--csv', default='results/primary/source_dataset.csv')
    ap.add_argument('--output', default=None)
    ap.add_argument('--repeats', type=int, default=None)
    ap.add_argument('--new-period', default=None, help='CSV of a later month with the same columns')
    ap.add_argument('--days', type=int, default=30, help='calendar days in the new period')
    a = ap.parse_args()
    data, _ = ex.load_data(a.csv)
    if a.new_period:
        evaluate_new_period(data, pd.read_csv(a.new_period), a.days, a.output or 'results/new_period', a.repeats)
    else:
        run(data, a.output or 'results/frozen_spec', a.repeats)
