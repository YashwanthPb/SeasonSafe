"""SeasonSafe online capacity policies in simulated arrival windows.

The public CSV has no timestamps, so arrival order within a month is SIMULATED (see specs/revised_spec.json,
"arrival_model"). Every policy here except offline_monthly_top_k uses only information available at
decision time: scores of sessions that have already arrived, a cutoff from an earlier month, and the
fixed daily capacity. No policy ever uses purchase labels.

Run as a script for the post-hoc companion analysis declared in PREREGISTRATION.md: the online policies
applied to the LOCKED primary model (boosting, eight arrival-context features, frozen October cutoff)
for November and December.

Usage: python online_queue.py --csv results/primary/source_dataset.csv --output results/queue
"""
from pathlib import Path
import argparse, json
import numpy as np
import pandas as pd

BUDGET = .10
POLICIES = ['end_of_day_top_k', 'adaptive_cutoff_daily_cap', 'fixed_cutoff_daily_cap',
            'fixed_cutoff_uncapped', 'offline_monthly_top_k']
ONLINE_FEASIBLE = {'end_of_day_top_k': True, 'adaptive_cutoff_daily_cap': True, 'fixed_cutoff_daily_cap': True,
                   'fixed_cutoff_uncapped': True, 'offline_monthly_top_k': False}
CAPPED = {'end_of_day_top_k', 'adaptive_cutoff_daily_cap', 'fixed_cutoff_daily_cap'}
CALENDAR_DAYS = {'Feb': 28, 'Mar': 31, 'May': 31, 'June': 30, 'Jun': 30, 'Jul': 31, 'Aug': 31, 'Sep': 30,
                 'Oct': 31, 'Nov': 30, 'Dec': 31, 'Jan': 31, 'Apr': 30}
POST_HOC = 'post-hoc (online policies on the locked model; arrival order simulated)'


def kth_cutoff(scores, fraction=BUDGET):
    """k-th highest score, k = floor(n * fraction): the rule used for every cutoff in this project."""
    s = np.sort(np.asarray(scores, float))
    return float(s[-max(1, int(np.floor(len(s) * fraction)))])


def daily_capacity(budget, n_days):
    """Spread the monthly budget over the days as evenly as integers allow; sums exactly to budget."""
    cum = np.floor(np.arange(n_days + 1) * budget / n_days).astype(int)
    return np.diff(cum)


def weekend_days(n_days):
    return np.array([d for d in range(n_days) if d % 7 in (5, 6)])


def as_weekend_flag(weekend):
    """experiment.prepare stores Weekend as the strings '0'/'1' (it is a categorical feature);
    np.asarray(..., bool) would read both as True. Convert explicitly and reject anything else."""
    v = pd.Series(np.asarray(weekend)).astype(str).str.strip().str.lower()
    out = v.map({'1': True, 'true': True, '0': False, 'false': False, '1.0': True, '0.0': False})
    if out.isna().any():
        raise ValueError('Unrecognised Weekend values: ' + ', '.join(sorted(set(v[out.isna()]))))
    return out.to_numpy(bool)


def arrival_schedule(weekend, n_days, rng, scenario='exchangeable', groups=None, window=10):
    """Return (day, order): a simulated day for every session and the overall arrival order.

    exchangeable: weekend sessions uniform over weekend days, others over weekdays.
    clustered: each group (TrafficType) arrives inside one random contiguous `window`-day block;
    the weekend flag is still respected inside the block."""
    weekend = as_weekend_flag(weekend)
    n = len(weekend)
    we = weekend_days(n_days)
    wd = np.setdiff1d(np.arange(n_days), we)
    day = np.empty(n, int)
    if scenario == 'exchangeable':
        day[weekend] = rng.choice(we, weekend.sum())
        day[~weekend] = rng.choice(wd, (~weekend).sum())
    elif scenario == 'clustered':
        groups = np.asarray(groups)
        for g in np.unique(groups):
            start = int(rng.integers(0, n_days - window + 1))
            block = np.arange(start, start + window)
            bwe, bwd = np.intersect1d(block, we), np.intersect1d(block, wd)
            m = groups == g
            day[m & weekend] = rng.choice(bwe, (m & weekend).sum())
            day[m & ~weekend] = rng.choice(bwd, (m & ~weekend).sum())
    else:
        raise ValueError(scenario)
    order = np.lexsort((rng.random(n), day))
    return day, order


def _top(idx, s, k, rng):
    """The k highest-scoring indices among idx, random tie-break."""
    if k <= 0 or len(idx) == 0:
        return idx[:0]
    return idx[np.lexsort((rng.random(len(idx)), -s[idx]))[:k]]


def run_policies(s, day, order, cap, prev_cutoff, rng, fraction=BUDGET):
    """Selection mask per policy for one month and one simulated arrival schedule."""
    s = np.asarray(s, float)
    n, n_days = len(s), len(cap)
    masks = {p: np.zeros(n, bool) for p in POLICIES}
    masks['fixed_cutoff_uncapped'] = s >= prev_cutoff
    masks['offline_monthly_top_k'][_top(np.arange(n), s, int(cap.sum()), rng)] = True
    by_day = [order[day[order] == d] for d in range(n_days)]  # each day's sessions in arrival order
    adaptive, seen = prev_cutoff, []
    for d, idx in enumerate(by_day):
        masks['end_of_day_top_k'][_top(idx, s, cap[d], rng)] = True
        masks['fixed_cutoff_daily_cap'][idx[s[idx] >= prev_cutoff][:cap[d]]] = True
        masks['adaptive_cutoff_daily_cap'][idx[s[idx] >= adaptive][:cap[d]]] = True
        if len(idx):
            seen.append(s[idx])
            adaptive = kth_cutoff(np.concatenate(seen), fraction)  # label-free, uses only arrived sessions
    return masks


def score_mask(y, day, cap, mask):
    y = np.asarray(y)
    load = np.bincount(day[mask], minlength=len(cap))
    k, B = int(mask.sum()), int(cap.sum())
    return {'budget': B, 'selected': k, 'fill': k / B if B else np.nan,
            'overflow_sessions': int(np.maximum(load - cap, 0).sum()),
            'idle_slots': int(np.maximum(cap - load, 0).sum()),
            'overflow_days': int((load > cap).sum()),
            'peak_day_load_ratio': float(np.max(load[cap > 0] / cap[cap > 0])) if (cap > 0).any() else np.nan,
            'buyers': int(y[mask].sum()), 'precision': float(y[mask].mean()) if k else np.nan}


def rule_scores(visitor_type, rng):
    """New visitors first, random order within group (fresh jitter per replicate)."""
    return (np.asarray(visitor_type) == 'New_Visitor').astype(float) + rng.random(len(visitor_type)) * 1e-3


def summarise(reps, keys):
    """Median and 2.5/97.5 percentiles of every metric across replicates."""
    metrics = ['selected', 'fill', 'overflow_sessions', 'idle_slots', 'overflow_days', 'peak_day_load_ratio',
               'buyers', 'precision']
    g = reps.groupby(keys)
    out = g[metrics].median().add_suffix('_median')
    out = out.join(g[metrics].quantile(.025).add_suffix('_p2_5')).join(g[metrics].quantile(.975).add_suffix('_p97_5'))
    out['budget'] = g['budget'].first()
    out['replicates'] = g.size()
    cols = ['budget', 'replicates'] + [f'{m}_{q}' for m in metrics for q in ('median', 'p2_5', 'p97_5')]
    return out[cols].reset_index()


def paired_difference(reps, keys, metric='precision'):
    """Model minus rule, paired within replicate (same arrival schedule and capacity)."""
    w = reps.pivot_table(index=keys + ['replicate'], columns='scorer', values=metric).reset_index()
    w['diff'] = w['model'] - w['rule']
    g = w.groupby(keys)['diff']
    return pd.DataFrame({'diff_median': g.median(), 'diff_p2_5': g.quantile(.025), 'diff_p97_5': g.quantile(.975),
                         'share_model_better': g.apply(lambda d: float((d > 0).mean()))}).reset_index()


# ---------------------------------------------------------------- post-hoc companion on the locked model
def run_locked(raw, output_dir='results/queue', locked_json='results/primary/locked_decisions.json', repeats=500):
    import experiment as ex
    import extended_analysis as ea
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    _, split, _ = ex.prepare(raw)
    train, val, test = split['train'], split['validation'], split['test']
    primary = ea.fit_primary(train)
    cut = kth_cutoff(primary.predict_proba(val[ex.CONTEXT])[:, 1])
    if Path(locked_json).exists():
        locked = json.loads(Path(locked_json).read_text())['thresholds']['0.1']
        if not np.isclose(cut, locked, rtol=0, atol=1e-9):
            raise RuntimeError(f'Refit cutoff {cut} != locked {locked}.')
    rng = np.random.default_rng(ex.SEED)
    rule_oct = None
    rows = []
    for month in ['Nov', 'Dec']:
        part = test[test.Month == month]
        y = part.Revenue.to_numpy()
        s_model = primary.predict_proba(part[ex.CONTEXT])[:, 1]
        n_days = CALENDAR_DAYS[month]
        cap = daily_capacity(int(np.floor(len(part) * BUDGET)), n_days)
        for scenario in ['exchangeable', 'clustered']:
            for r in range(repeats):
                day, order = arrival_schedule(part.Weekend.to_numpy(), n_days, rng, scenario, part.TrafficType.to_numpy())
                rule_oct = kth_cutoff(rule_scores(val.VisitorType, rng))  # rule's own October cutoff
                for scorer, s, c in [('model', s_model, cut), ('rule', rule_scores(part.VisitorType, rng), rule_oct)]:
                    for pol, m in run_policies(s, day, order, cap, c, rng).items():
                        rows.append({'month': month, 'scenario': scenario, 'replicate': r, 'scorer': scorer,
                                     'policy': pol, 'online_feasible': ONLINE_FEASIBLE[pol], **score_mask(y, day, cap, m)})
    reps = pd.DataFrame(rows)
    keys = ['month', 'scenario', 'scorer', 'policy']
    summ = summarise(reps, keys)
    diff = paired_difference(reps, ['month', 'scenario', 'policy'])
    for d in (reps, summ, diff):
        d.insert(0, 'analysis_status', POST_HOC)
    reps.to_csv(out / 'queue_replicates.csv.gz', index=False)
    summ.to_csv(out / 'queue_summary.csv', index=False)
    diff.to_csv(out / 'queue_model_minus_rule_precision.csv', index=False)
    (out / 'README.md').write_text(
        '# Online queue simulation on the locked model (post-hoc)\n\nGenerated by online_queue.py. Arrival order '
        'inside each month is simulated (no timestamps exist); see specs/revised_spec.json "arrival_model". '
        f'{repeats} replicates per month and scenario. The locked model, features and October cutoff are unchanged. '
        'offline_monthly_top_k is not feasible online and is a reference only.\n', encoding='utf-8')
    print('Queue outputs:', out.resolve())
    return reps, summ, diff


if __name__ == '__main__':
    import experiment as ex
    ap = argparse.ArgumentParser()
    ap.add_argument('--csv', default='results/primary/source_dataset.csv')
    ap.add_argument('--output', default='results/queue')
    ap.add_argument('--repeats', type=int, default=500)
    a = ap.parse_args()
    data, _ = ex.load_data(a.csv)
    run_locked(data, a.output, repeats=a.repeats)
