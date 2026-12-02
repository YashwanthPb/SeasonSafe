"""Software checks for decomposition.py and replication_retailrocket.py (synthetic data only)."""
import hashlib, sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
import decomposition as dc  # noqa: E402
import replication_retailrocket as rr  # noqa: E402

REPLICATION_SPEC_SHA256 = '440bfbd8f421047dd560fd54c9a19a44327a94c45fca521ec8788c4605c625bd'


def test_replication_spec_unchanged_since_commit():
    assert hashlib.sha256((ROOT / 'specs' / 'replication_spec.json').read_bytes()).hexdigest() == REPLICATION_SPEC_SHA256


def test_shift_share_sums_and_full_cells_have_no_within_term():
    rng = np.random.default_rng(0)
    cells_ref, cells_m = rng.integers(0, 20, 500), rng.integers(0, 25, 700)  # month has unseen cells
    score = rng.random(25)
    tau = .6
    r = dc.shift_share(cells_ref, score[cells_ref] >= tau, cells_m, score[cells_m] >= tau)
    assert r['change'] == pytest.approx(r['mix'] + r['within'])
    assert r['within'] == pytest.approx(0, abs=1e-12)  # same scorer, same cells: pure covariate shift
    coarse = dc.shift_share(cells_ref % 3, score[cells_ref] >= tau, cells_m % 3, score[cells_m] >= tau)
    assert coarse['change'] == pytest.approx(r['change'])


def _events():
    base = pd.Timestamp('2015-05-03 03:00', tz='UTC').value // 10**6
    day, minute = 86400000, 60000
    rows = [  # visitor 1: session at day 0, purchase; returns day 20 and day 40 (beyond 14 days after day 20)
        (base + 0, 1, 'view'), (base + 5 * minute, 1, 'addtocart'), (base + 10 * minute, 1, 'transaction'),
        (base + 20 * day, 1, 'view'), (base + 20 * day + 40 * minute, 1, 'view'),  # gap > 30 min: 2 sessions
        (base + 30 * day, 1, 'view'),
        (base + 50 * day, 1, 'view'),
        (base + 21 * day, 2, 'view')]
    return pd.DataFrame(rows, columns=['timestamp', 'visitorid', 'event']).assign(itemid=1, transactionid=np.nan)


def test_sessionise_gap_history_and_burn_in():
    s = rr.sessionise(_events())
    assert (s.local >= rr.BURN_IN_END).all()  # day-0 session is history only
    v1 = s[s.visitorid == 1].sort_values('start').reset_index(drop=True)
    assert len(v1) == 4  # day 20 splits into two sessions; day 30; day 50
    assert v1.new14.tolist() == ['new', 'returning', 'returning', 'new']
    assert v1.prior_sessions14.tolist() == ['0', '1', '2-4', '0']
    assert v1.prior_purchase14.tolist() == ['0', '0', '0', '0']  # day-0 purchase is older than 14 days
    assert s.y.sum() == 0


def test_weighted_cell_fit_matches_row_level_fit():
    rng = np.random.default_rng(1)
    n = 3000
    d = pd.DataFrame({f: rng.choice(['a', 'b', 'c'], n) for f in rr.FEATS})
    d['y'] = (rng.random(n) < np.where(d.new14 == 'a', .3, .1)).astype(int)
    d['cell'] = d[rr.FEATS].agg('|'.join, axis=1)
    d['date'] = pd.Timestamp('2015-06-01')
    m = rr.fit_cells(rr.cell_table(d))
    from sklearn.compose import ColumnTransformer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import OneHotEncoder
    row = Pipeline([('oh', ColumnTransformer([('c', OneHotEncoder(handle_unknown='ignore'), rr.FEATS)])),
                    ('lr', LogisticRegression(C=1.0, max_iter=2000))]).fit(d[rr.FEATS], d.y)
    assert np.allclose(m.predict_proba(d[rr.FEATS])[:, 1], row.predict_proba(d[rr.FEATS])[:, 1], atol=1e-4)
