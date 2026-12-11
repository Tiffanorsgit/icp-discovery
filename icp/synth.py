"""Synthetic B2B SaaS deals. Planted truth: 51-200 employee fintech and D2C companies
that came in via referral or inbound win more, buy bigger and close faster."""
import numpy as np
import pandas as pd

INDUSTRIES = ["fintech", "d2c", "edtech", "healthtech", "logistics", "agency"]


def make(n=2400, seed=21):
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({
        "deal_id": [f"D{i}" for i in range(n)],
        "industry": rng.choice(INDUSTRIES, n, p=[.2, .2, .18, .14, .14, .14]),
        "employees": rng.choice([5, 30, 120, 500, 2500], n, p=[.2, .28, .27, .17, .08]) * rng.uniform(.6, 1.4, n),
        "region": rng.choice(["south", "west", "north", "international"], n, p=[.35, .3, .2, .15]),
        "source": rng.choice(["outbound", "inbound", "referral", "partner"], n, p=[.45, .3, .12, .13]),
    })
    d["employees"] = d["employees"].round().astype(int)
    mid = d["employees"].between(51, 200)
    good_ind = d["industry"].isin(["fintech", "d2c"])
    warm = d["source"].isin(["referral", "inbound"])
    p = 0.14 + 0.12 * mid + 0.1 * good_ind + 0.08 * warm - 0.08 * (d["industry"] == "agency") - 0.07 * (d["employees"] <= 10)
    d["outcome"] = np.where(rng.random(n) < p, "won", "lost")
    size_mult = np.select([d.employees <= 10, d.employees <= 50, d.employees <= 200, d.employees <= 1000], [0.3, 0.7, 1.2, 2.2], 3.5)
    d["amount"] = np.round(rng.lognormal(12.2, 0.4, n) * size_mult * (1 + 0.3 * good_ind), -3)
    d["cycle_days"] = np.round(rng.gamma(4, 9, n) * np.select([d.employees > 1000, d.employees > 200], [2.6, 1.6], 1.0) * (1 - 0.3 * warm)).astype(int) + 5
    return d
