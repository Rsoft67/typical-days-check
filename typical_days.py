"""What does a planning model lose when it replaces a year by a few typical days?

Storage of 1 MW buys and sells against known hourly prices (perfect foresight).
Reference: the whole year in one linear programme. Shortcut: K typical days or
weeks, each solved alone (it ends as full as it began) and multiplied by its weight.
"""
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import diags, eye, hstack, csr_matrix

EFFICIENCY = 0.85  # round trip, same for every duration: a round assumption


def storage_margin(prices, hours, efficiency=EFFICIENCY):
    """Best yearly margin in EUR for 1 MW able to discharge for `hours` hours.

    Variables per hour: charge, discharge, level at the end of the hour.
    The level is cyclic: the last hour feeds the first one.
    """
    p = np.asarray(prices, float)
    n = len(p)
    one = np.sqrt(efficiency)
    shift = csr_matrix((np.ones(n), (np.arange(n), (np.arange(n) - 1) % n)), shape=(n, n))
    balance = hstack([-one * eye(n), eye(n) / one, eye(n) - shift]).tocsr()
    power = hstack([eye(n), eye(n), csr_matrix((n, n))]).tocsr()
    cost = np.concatenate([p, -p, np.zeros(n)])
    bounds = [(0, 1)] * (2 * n) + [(0, hours / one)] * n
    r = linprog(cost, A_ub=power, b_ub=np.ones(n), A_eq=balance, b_eq=np.zeros(n),
                bounds=bounds, method="highs")
    if r.status != 0:
        raise RuntimeError(r.message)
    return -r.fun


def typical_blocks(prices, block, k, seed=0, tries=20):
    """k-means on blocks of `block` hours. Returns real blocks (the one nearest
    to each centre), the average blocks, and the number of blocks in each group."""
    x = np.asarray(prices, float)
    x = x[: len(x) // block * block].reshape(-1, block)
    best = None
    for t in range(tries):
        rng = np.random.default_rng(seed * 1000 + t)
        c = x[rng.choice(len(x), k, replace=False)]
        for _ in range(100):
            d = ((x[:, None] - c[None]) ** 2).sum(2)
            g = d.argmin(1)
            new = np.array([x[g == j].mean(0) if (g == j).any() else c[j] for j in range(k)])
            if np.allclose(new, c):
                break
            c = new
        d = ((x[:, None] - c[None]) ** 2).sum(2)
        g = d.argmin(1)
        loss = d.min(1).sum()
        if best is None or loss < best[0]:
            best = (loss, c, g, d)
    _, c, g, d = best
    keep = [j for j in range(k) if (g == j).any()]
    real = np.array([x[np.where(g == j)[0][d[g == j, j].argmin()]] for j in keep])
    return real, c[keep], np.array([(g == j).sum() for j in keep])


def shortcut_margin(prices, hours, block, k, real=True, seed=0):
    chosen, mean, weight = typical_blocks(prices, block, k, seed)
    blocks = chosen if real else mean
    scale = len(prices) / (weight.sum() * block)
    return scale * sum(w * storage_margin(b, hours) for b, w in zip(blocks, weight))


def alone_margin(prices, hours, block):
    """Every real block of the year solved alone: no reduction of the data,
    only the link between blocks is cut."""
    x = np.asarray(prices, float)
    m = len(x) // block * block
    return len(x) / m * sum(storage_margin(b, hours) for b in x[:m].reshape(-1, block))
