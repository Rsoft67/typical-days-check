import numpy as np
from typical_days import storage_margin, typical_blocks, shortcut_margin, alone_margin


def test_flat_price_earns_nothing():
    assert abs(storage_margin(np.full(48, 50.0), 4)) < 1e-6


def test_one_cheap_and_one_dear_hour_by_hand():
    p = np.full(24, 50.0); p[3] = 10; p[18] = 100
    # one hour of storage: buy 1 MWh at 10, sell 0.81 at 100. Buying at 50 to fill
    # the rest costs 0.19/0.81*50 less than it brings (selling 0.19 at 100)
    got = storage_margin(p, 1, efficiency=0.81)
    by_hand = 0.81 * 100 - 10 + 0.19 * 100 - 0.19 / 0.81 * 50
    assert abs(got - by_hand) < 1e-6


def test_longer_storage_never_earns_less():
    p = np.random.default_rng(1).normal(60, 30, 24 * 14)
    v = [storage_margin(p, h) for h in (1, 4, 24, 72)]
    assert all(b >= a - 1e-6 for a, b in zip(v, v[1:]))


def test_when_all_days_are_kept_the_shortcut_is_every_day_alone():
    p = np.random.default_rng(2).normal(60, 30, 24 * 10)
    assert abs(shortcut_margin(p, 4, 24, 10) - alone_margin(p, 4, 24)) < 1e-6


def test_weights_cover_the_year_and_the_days_are_real():
    p = np.random.default_rng(3).normal(60, 30, 24 * 60)
    real, _, w = typical_blocks(p, 24, 6)
    days = p.reshape(-1, 24)
    assert w.sum() == 60 and all((days == r).all(1).any() for r in real)
