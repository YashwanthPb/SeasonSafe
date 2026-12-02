"""Software checks for the online queue policies and the frozen-spec evaluation (synthetic data only).

Run: python -m pytest -q
"""
import hashlib, json, sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import online_queue as oq  # noqa: E402
import frozen_spec_evaluation as fse  # noqa: E402
from test_experiment import synthetic  # noqa: E402

FROZEN_SPEC_SHA256 = '6acd006437558ed2d1cd1d61f638a1768877a5538c2681b52dc1a08a79a18e2e'


def test_frozen_spec_unchanged_since_commit():
    """revised_spec.json must stay byte-identical to the version committed before any result (5b9c2b1)."""
    assert hashlib.sha256((ROOT / 'specs' / 'revised_spec.json').read_bytes()).hexdigest() == FROZEN_SPEC_SHA256


def test_spec_features_exclude_month_and_specialday():
    assert 'Month' not in fse.FEATS and 'SpecialDay' not in fse.FEATS and len(fse.FEATS) == 6


def test_daily_capacity_sums_to_budget_and_is_even():
    for B, D in [(299, 30), (172, 31), (5, 31), (0, 28)]:
        c = oq.daily_capacity(B, D)
        assert c.sum() == B and len(c) == D and (c.max() - c.min() <= 1)


def _month(n=400, seed=0):
    rng = np.random.default_rng(seed)
    return rng.random(n), rng.random(n) < .25, rng.integers(1, 6, n), rng


def test_arrival_schedule_respects_weekend_flag_and_clusters():
    s, weekend, tt, rng = _month()
    we = set(oq.weekend_days(30))
    for scen in ['exchangeable', 'clustered']:
        day, order = oq.arrival_schedule(weekend, 30, rng, scen, tt)
        assert all((d in we) == w for d, w in zip(day, weekend))
        assert sorted(order) == list(range(len(s))) and np.all(np.diff(day[order]) >= 0)
        if scen == 'clustered':
            for g in np.unique(tt):
                assert np.ptp(day[tt == g]) < 10


def test_weekend_flag_from_prepared_data_is_not_all_true():
    """Regression: prepare() stores Weekend as '0'/'1' strings; both must not map to True."""
    import experiment as ex
    df, _, _ = ex.prepare(synthetic())
    flag = oq.as_weekend_flag(df.Weekend)
    assert flag.sum() == (df.Weekend == '1').sum() and 0 < flag.mean() < 1


def test_end_of_day_top_k_fills_budget_on_prepared_month():
    import experiment as ex
    df, _, _ = ex.prepare(synthetic())
    part = df[df.Month == 'Nov']
    rng = np.random.default_rng(0)
    cap = oq.daily_capacity(int(np.floor(len(part) * .1)), 30)
    day, order = oq.arrival_schedule(part.Weekend, 30, rng)
    m = oq.run_policies(rng.random(len(part)), day, order, cap, .5, rng)['end_of_day_top_k']
    assert m.sum() == cap.sum()  # 250 sessions over 30 days always cover the ~1 slot per day


def test_capped_policies_never_exceed_daily_capacity():
    s, weekend, tt, rng = _month()
    cap = oq.daily_capacity(40, 30)
    for scen in ['exchangeable', 'clustered']:
        day, order = oq.arrival_schedule(weekend, 30, rng, scen, tt)
        masks = oq.run_policies(s, day, order, cap, .7, rng)
        for p in oq.CAPPED:
            assert oq.score_mask(np.zeros(len(s)), day, cap, masks[p])['overflow_sessions'] == 0, p
        load = np.bincount(day[masks['end_of_day_top_k']], minlength=30)
        assert np.array_equal(load, np.minimum(cap, np.bincount(day, minlength=30)))
        assert np.array_equal(masks['fixed_cutoff_uncapped'], s >= .7)
        assert masks['offline_monthly_top_k'].sum() == cap.sum()


def test_online_policies_do_not_look_ahead():
    """Changing the scores of sessions that arrive on later days must not change earlier decisions."""
    s, weekend, tt, rng = _month()
    day, order = oq.arrival_schedule(weekend, 30, np.random.default_rng(1))
    cap = oq.daily_capacity(40, 30)
    base = oq.run_policies(s, day, order, cap, .7, np.random.default_rng(2))
    s2 = s.copy(); later = day >= 15
    s2[later] = np.random.default_rng(3).random(later.sum())
    alt = oq.run_policies(s2, day, order, cap, .7, np.random.default_rng(2))
    early = day < 15
    for p in ['end_of_day_top_k', 'adaptive_cutoff_daily_cap', 'fixed_cutoff_daily_cap', 'fixed_cutoff_uncapped']:
        assert np.array_equal(base[p][early], alt[p][early]), p


def test_frozen_spec_quick_run(tmp_path):
    reps, summ, hyp = fse.run(synthetic(), tmp_path, repeats=3, quick=True)
    assert set(reps.month) == {'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'}
    assert set(reps.layer) == set(fse.LAYERS)
    o = pd.read_csv(tmp_path / 'origins.csv').set_index('test_month')
    assert o.loc['Jul', 'cutoff_month'] == 'June' and o.loc['Jul', 'training_months'] == 'Feb,Mar,May'
    assert o.loc['Dec', 'cutoff_month'] == 'Nov' and 'Oct' in o.loc['Dec', 'training_months']
    capped = reps[reps.policy.isin(oq.CAPPED)]
    assert (capped.overflow_sessions == 0).all()
    assert {'H1', 'H2', 'H3'} <= set(json.loads((tmp_path / 'hypotheses.json').read_text()))


def test_new_period_entry_point(tmp_path):
    raw = synthetic()
    new = synthetic(seed=5)
    new = new[new.Month == 'Nov'].assign(Month='Jan')
    summ = fse.evaluate_new_period(raw, new, 31, tmp_path, repeats=2)
    assert (tmp_path / 'policy_summary.csv').exists() and set(summ.month) == {'new_period'}


def test_locked_queue_quick_run(tmp_path):
    reps, summ, diff = oq.run_locked(synthetic(), tmp_path, locked_json=tmp_path / 'none.json', repeats=2)
    assert set(reps.scenario) == {'exchangeable', 'clustered'} and set(reps.scorer) == {'model', 'rule'}
    assert (reps[reps.policy.isin(oq.CAPPED)].overflow_sessions == 0).all()
