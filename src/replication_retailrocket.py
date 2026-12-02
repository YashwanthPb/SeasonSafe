"""Replicate the frozen SeasonSafe policy test on a second, timestamped dataset (specs/replication_spec.json, frozen-rr-v1).

Retailrocket events (May-Sep 2015) have real timestamps and visitor ids, so arrivals are REAL here, not
simulated. Arrival features use only each visitor's events before the session starts.

Usage:
  python replication_retailrocket.py --events PATH/events.csv --output results/replication
  (omit --events to download the mirror named in replication_spec.json; the SHA-256 is checked)
"""
from pathlib import Path
import argparse, hashlib, json, urllib.request
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

import online_queue as oq
from decomposition import shift_share

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / 'specs' / 'replication_spec.json').read_text(encoding='utf-8'))
URL = ('https://huggingface.co/datasets/DanielKiani/RetailRocket-Recommender-Data/resolve/main/'
       'data/RetailRocket-Recommender-Data/data/events.csv')
FEATS = ['new14', 'prior_sessions14', 'prior_cart14', 'prior_purchase14', 'hour_bin', 'weekend']
LOCAL = pd.Timedelta(hours=3)
GAP_MS, WINDOW_MS = 30 * 60 * 1000, 14 * 24 * 3600 * 1000
BURN_IN_END = pd.Timestamp('2015-05-17')
MONTHS = {5: 'May', 6: 'Jun', 7: 'Jul', 8: 'Aug', 9: 'Sep'}
LAYERS = ['B_plus_cutoff', 'C_plus_training', 'D_plus_test_days']
STATUS = 'frozen-rr-v1 replication on Retailrocket (spec committed before outcomes; real timestamps)'
FRACTION = .10  # capacity fraction; 0.01 only for the sensitivity in sensitivity_budget_spec.json


# ---------------------------------------------------------------- data
def load_events(path=None):
    raw = Path(path).read_bytes() if path else urllib.request.urlopen(URL, timeout=600).read()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != SPEC['dataset']['sha256']:
        raise RuntimeError(f'events.csv hash {sha} does not match the frozen specification.')
    import io
    return pd.read_csv(io.BytesIO(raw))


def sessionise(ev):
    """One row per session with history-only arrival features and the purchase label."""
    ev = ev.sort_values(['visitorid', 'timestamp'], kind='mergesort').reset_index(drop=True)
    ts, vid = ev.timestamp.to_numpy(np.int64), ev.visitorid.to_numpy()
    new = np.ones(len(ev), bool)
    new[1:] = (vid[1:] != vid[:-1]) | (ts[1:] - ts[:-1] > GAP_MS)
    ev['sid'] = np.cumsum(new) - 1
    ev['is_tx'], ev['is_cart'] = ev.event.eq('transaction'), ev.event.eq('addtocart')
    g = ev.groupby('sid', sort=True)
    s = pd.DataFrame({'visitorid': g.visitorid.first(), 'start': g.timestamp.min(),
                      'tx': g.is_tx.max(), 'cart': g.is_cart.max()}).reset_index(drop=True)
    s = s.sort_values(['visitorid', 'start'], kind='mergesort').reset_index(drop=True)
    rank = s.visitorid.rank(method='dense').to_numpy(np.int64)
    key = rank * 10**11 + (s.start.to_numpy(np.int64) - s.start.min())
    i = np.arange(len(s))
    lo = np.searchsorted(key, key - WINDOW_MS, side='left')  # first session of same visitor within 14 days
    prior = i - lo
    ctx, ccart = np.concatenate([[0], np.cumsum(s.tx.to_numpy())]), np.concatenate([[0], np.cumsum(s.cart.to_numpy())])
    prior_tx, prior_cart = ctx[i] - ctx[lo], ccart[i] - ccart[lo]
    local = pd.to_datetime(s.start, unit='ms') + LOCAL
    s['local'] = local
    s['month'] = local.dt.month.map(MONTHS)
    s['date'] = local.dt.normalize()
    s['new14'] = np.where(prior == 0, 'new', 'returning')
    s['prior_sessions14'] = pd.cut(prior, [-1, 0, 1, 4, np.inf], labels=['0', '1', '2-4', '5+']).astype(str)
    s['prior_cart14'] = (prior_cart > 0).astype(int).astype(str)
    s['prior_purchase14'] = (prior_tx > 0).astype(int).astype(str)
    s['hour_bin'] = (local.dt.hour // 4 * 4).astype(str)
    s['weekend'] = (local.dt.dayofweek >= 5).astype(int).astype(str)
    s['y'] = s.tx.astype(int)
    s = s[s.local >= BURN_IN_END].sort_values('start', kind='mergesort').reset_index(drop=True)
    s['cell'] = s[FEATS].agg('|'.join, axis=1)
    return s


# ---------------------------------------------------------------- model on aggregated cells
def fit_cells(cells):
    """cells: DataFrame with FEATS, n, pos. Weighted LR on cell counts = row-level LR likelihood."""
    c = cells[cells.n > 0]
    X = pd.concat([c[FEATS], c[FEATS]], ignore_index=True)
    y = np.r_[np.ones(len(c)), np.zeros(len(c))]
    w = np.r_[c.pos.to_numpy(float), (c.n - c.pos).to_numpy(float)]
    keep = w > 0
    m = SPEC['model']
    pipe = Pipeline([('oh', ColumnTransformer([('c', OneHotEncoder(handle_unknown='ignore'), FEATS)])),
                     ('lr', LogisticRegression(C=m['C'], max_iter=m['max_iter'], random_state=m['seed']))])
    return pipe.fit(X[keep], y[keep], lr__sample_weight=w[keep])


def cell_table(sess, day_weights=None):
    """Aggregate sessions to cells, optionally weighting each date by its bootstrap multiplicity."""
    d = sess[['cell', 'date', 'y'] + FEATS]
    if day_weights is not None:
        d = d.assign(wt=d.date.map(day_weights).fillna(0).to_numpy())
    else:
        d = d.assign(wt=1.0)
    g = d.assign(pos=d.y * d.wt).groupby('cell')
    out = g[FEATS].first()
    out['n'], out['pos'] = g.wt.sum(), g.pos.sum()
    return out.reset_index()


def score(model, sess):
    cells = sess[['cell'] + FEATS].drop_duplicates('cell')
    sc = pd.Series(model.predict_proba(cells[FEATS])[:, 1], index=cells.cell.to_numpy())
    return sess.cell.map(sc).to_numpy()


def boot_days(dates, rng):
    u = np.array(sorted(dates.unique()))
    pick = u[rng.integers(0, len(u), len(u))]
    return pick, pd.Series(pick).value_counts()


def assemble(sess, picked_days):
    """Rebuild a month from resampled days, keeping each day's real intraday order."""
    parts = [sess[sess.date == d] for d in picked_days]
    out = pd.concat(parts, ignore_index=True)
    out['day'] = np.repeat(np.arange(len(parts)), [len(p) for p in parts])
    return out


def month_days(sess):
    d = sess.copy()
    d['day'] = d.date.rank(method='dense').astype(int).to_numpy() - 1
    return d


# ---------------------------------------------------------------- evaluation
def rule_scorer(train):
    rates = train.groupby('new14').y.mean()
    return lambda sess, rng: sess.new14.map(rates).fillna(train.y.mean()).to_numpy() + rng.random(len(sess)) * 1e-9


def evaluate(test, cut_scores_model, cut_scores_rule, model, rule, rng):
    n_days = test.day.max() + 1
    cap = oq.daily_capacity(int(np.floor(len(test) * FRACTION)), n_days)
    day = test.day.to_numpy()
    order = np.lexsort((test.start.to_numpy(), day))
    y = test.y.to_numpy()
    rows = []
    for scorer, s, cut in [('model', score(model, test), oq.kth_cutoff(cut_scores_model, FRACTION)),
                           ('rule', rule(test, rng), oq.kth_cutoff(cut_scores_rule, FRACTION))]:
        for pol, mask in oq.run_policies(s, day, order, cap, cut, rng, FRACTION).items():
            rows.append({'scorer': scorer, 'policy': pol, 'online_feasible': oq.ONLINE_FEASIBLE[pol],
                         **oq.score_mask(y, day, cap, mask)})
    return rows


def run(sess, output_dir='results/replication', repeats=None):
    repeats = repeats or SPEC['replicates']
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SPEC['model']['seed'])
    order_m = ['May', 'Jun', 'Jul', 'Aug', 'Sep']
    reps, ranks, origins, forecast, decomp = [], [], [], [], []
    for test_m in SPEC['rolling_origin']['test_months']:
        k = order_m.index(test_m)
        train = sess[sess.month.isin(order_m[:k - 1])]
        cutm, test = sess[sess.month == order_m[k - 1]], month_days(sess[sess.month == test_m])
        origins.append({'test_month': test_m, 'cutoff_month': order_m[k - 1], 'training_months': ','.join(order_m[:k - 1]),
                        'n_train': len(train), 'n_cutoff': len(cutm), 'n_test': len(test), 'test_days': int(test.day.max() + 1),
                        'budget': int(np.floor(len(test) * FRACTION))})
        model = fit_cells(cell_table(train))
        rule = rule_scorer(train)
        sc_m, sc_r = score(model, cutm), rule(cutm, rng)
        for r in evaluate(test, sc_m, sc_r, model, rule, rng):
            reps.append({'month': test_m, 'layer': 'point', 'replicate': 0, **r})
        # ranking metrics, decomposition and first-week forecast (point model)
        st = score(model, test)
        for name, s in [('model', st), ('rule', rule(test, rng))]:
            ranks.append({'month': test_m, 'scorer': name, 'n': len(test), 'purchase_rate': float(test.y.mean()),
                          'average_precision': float(average_precision_score(test.y, s)),
                          'roc_auc': float(roc_auc_score(test.y, s))})
        tau = oq.kth_cutoff(sc_m, FRACTION)
        for gname, cols in {'new14': ['new14'], 'hour_bin': ['hour_bin'], 'new14 x hour_bin': ['new14', 'hour_bin'],
                            'all model features (cell)': FEATS}.items():
            decomp.append({'dataset': 'Retailrocket', 'model': 'frozen-rr-v1 logistic', 'month': test_m,
                           'reference': order_m[k - 1], 'grouping': gname,
                           **shift_share(cutm[cols].agg('|'.join, axis=1), sc_m >= tau,
                                         test[cols].agg('|'.join, axis=1), st >= tau)})
        first = test.day < 7
        full_share, wk_share = float((st >= tau).mean()), float((st[first] >= tau).mean())
        target = int(np.floor(len(test) * FRACTION)) / len(test)
        forecast.append({'month': test_m, 'full_month_share': full_share, 'first_week_share': wk_share,
                         'target_share': target, 'abs_error_assume_target': abs(full_share - target),
                         'abs_error_first_week': abs(full_share - wk_share)})
        # uncertainty layers
        for layer in LAYERS:
            li = LAYERS.index(layer)
            for r in range(repeats):
                cd, _ = boot_days(cutm.date, rng)
                cut_b = assemble(cutm, cd)
                if li >= 1:
                    _, w = boot_days(train.date, rng)
                    mdl = fit_cells(cell_table(train, w))
                else:
                    mdl = model
                te = assemble(test, boot_days(test.date, rng)[0]) if li >= 2 else test
                for row in evaluate(te, score(mdl, cut_b), rule(cut_b, rng), mdl, rule, rng):
                    reps.append({'month': test_m, 'layer': layer, 'replicate': r, **row})
        print(f'{test_m}: done', flush=True)
    reps = pd.DataFrame(reps)
    summ = oq.summarise(reps, ['month', 'layer', 'scorer', 'policy'])
    diff = oq.paired_difference(reps, ['month', 'layer', 'policy'])
    hyp = hypotheses(reps, summ, pd.DataFrame(forecast))
    for d in (reps, summ, diff):
        d.insert(0, 'analysis_status', STATUS)
    reps.to_csv(out / 'replicates.csv.gz', index=False)
    summ.to_csv(out / 'policy_summary.csv', index=False)
    diff.to_csv(out / 'model_minus_rule_precision.csv', index=False)
    pd.DataFrame(origins).to_csv(out / 'origins.csv', index=False)
    pd.DataFrame(ranks).to_csv(out / 'ranking_metrics.csv', index=False)
    pd.DataFrame(forecast).to_csv(out / 'first_week_forecast.csv', index=False)
    pd.DataFrame(decomp).to_csv(out / 'shift_share.csv', index=False)
    (out / 'hypotheses.json').write_text(json.dumps({'spec_version': SPEC['spec_version'], 'status': STATUS,
                                                     'replicates': repeats, **hyp}, indent=2), encoding='utf-8')
    print('Replication outputs:', out.resolve())
    return reps, summ, hyp


def hypotheses(reps, summ, fc):
    m = summ[summ.scorer == 'model']
    pt = m[(m.layer == 'point') & (m.policy == 'fixed_cutoff_uncapped')].set_index('month')
    miss = (pt.fill_median - 1).abs() > .05
    c = m[m.layer == 'C_plus_training'].set_index(['policy', 'month'])
    eod, ad = c.loc['end_of_day_top_k'], c.loc['adaptive_cutoff_daily_cap']
    d = reps[(reps.layer == 'D_plus_test_days') & (reps.policy == 'end_of_day_top_k')]
    g = d.groupby(['replicate', 'scorer'])[['buyers', 'selected']].sum()
    p = (g.buyers / g.selected).unstack('scorer')
    diff = p['model'] - p['rule']
    lo, hi = float(diff.quantile(.025)), float(diff.quantile(.975))
    better = fc.abs_error_first_week < fc.abs_error_assume_target
    return {
        'H1_rr': {'rule': SPEC['hypotheses']['H1_rr'], 'fill_by_month': pt.fill_median.round(4).to_dict(),
                  'months_missing': int(miss.sum()), 'supported': bool(miss.sum() >= 2)},
        'H2a_rr': {'rule': SPEC['hypotheses']['H2a_rr'], 'fill_p2_5': eod.fill_p2_5.round(4).to_dict(),
                   'max_overflow_p97_5': float(eod.overflow_sessions_p97_5.max()),
                   'supported': bool((eod.overflow_sessions_p97_5 == 0).all() and (eod.fill_p2_5 >= .95).all())},
        'H2b_rr': {'rule': SPEC['hypotheses']['H2b_rr'], 'fill_p2_5': ad.fill_p2_5.round(4).to_dict(),
                   'supported': bool((ad.fill_p2_5 >= .90).all())},
        'H3_rr': {'rule': SPEC['hypotheses']['H3_rr'], 'model_precision_median': float(p['model'].median()),
                  'rule_precision_median': float(p['rule'].median()), 'diff_median': float(diff.median()),
                  'diff_p2_5': lo, 'diff_p97_5': hi, 'share_model_better': float((diff > 0).mean()),
                  'verdict': 'model better' if lo > 0 else 'model worse' if hi < 0 else 'no difference established'},
        'H4_rr': {'rule': SPEC['hypotheses']['H4_rr'], 'months_first_week_better': int(better.sum()),
                  'supported': bool(better.sum() >= 2)}}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--events', default=None)
    ap.add_argument('--output', default='results/replication')
    ap.add_argument('--repeats', type=int, default=None)
    ap.add_argument('--fraction', type=float, default=.10,
                    help='0.10 primary; 0.01 = budget sensitivity (sensitivity_budget_spec.json)')
    a = ap.parse_args()
    FRACTION = a.fraction
    if FRACTION != .10:
        STATUS = f'budget sensitivity {FRACTION:g} (sensitivity_budget_spec.json; specified after 10% results, committed before its own)'
    sess = sessionise(load_events(a.events))
    run(sess, a.output, a.repeats)
