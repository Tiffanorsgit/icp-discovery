"""ICP discovery from CRM deal history.

The question is not "who do we win?" but "where does a sales hour turn into the
most revenue?". So each segment is scored on revenue velocity:

    win rate × average deal size ÷ average sales cycle

Win rates are shrunk toward the overall rate (beta prior) so a segment with three
lucky deals can't top the list. Segments need a minimum number of deals.
"""
from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd

PRIOR = 10.0  # pseudo-deals of shrinkage toward the overall win rate


def _prepare(deals: pd.DataFrame) -> pd.DataFrame:
    d = deals.copy()
    d["won"] = d["outcome"].str.lower().eq("won").astype(int)
    if "employees" in d:
        d["company_size"] = pd.cut(d["employees"], [0, 10, 50, 200, 1000, np.inf],
                                   labels=["1-10", "11-50", "51-200", "201-1000", "1000+"]).astype(str)
    return d


def _score(g: pd.DataFrame, overall_win: float, overall_vel: float) -> dict:
    n, w = len(g), int(g["won"].sum())
    wr = (w + PRIOR * overall_win) / (n + PRIOR)
    won = g[g["won"] == 1]
    acv = float(won["amount"].mean()) if len(won) else 0.0
    cycle = float(won["cycle_days"].mean()) if len(won) else np.nan
    vel = wr * acv / cycle if cycle and cycle > 0 else 0.0
    return {"deals": n, "won": w, "win_rate": wr, "avg_won_deal": acv,
            "avg_cycle_days": cycle, "velocity_per_day": vel, "velocity_index": vel / overall_vel if overall_vel else 0}


def _overall(d):
    wr = d["won"].mean()
    won = d[d["won"] == 1]
    return wr, wr * won["amount"].mean() / won["cycle_days"].mean()


def attribute_table(deals: pd.DataFrame, attributes: list[str], min_deals: int = 30) -> pd.DataFrame:
    d = _prepare(deals)
    ow, ov = _overall(d)
    rows = []
    for a in attributes:
        for val, g in d.groupby(a):
            if len(g) >= min_deals:
                rows.append({"attribute": a, "value": val, **_score(g, ow, ov)})
    return pd.DataFrame(rows).sort_values("velocity_index", ascending=False).reset_index(drop=True)


def segments(deals: pd.DataFrame, attributes: list[str], depth: int = 2, min_deals: int = 40) -> pd.DataFrame:
    d = _prepare(deals)
    ow, ov = _overall(d)
    rows = []
    for k in range(1, depth + 1):
        for combo in combinations(attributes, k):
            for vals, g in d.groupby(list(combo)):
                if len(g) >= min_deals:
                    vals = vals if isinstance(vals, tuple) else (vals,)
                    rows.append({"segment": " & ".join(f"{a}={v}" for a, v in zip(combo, vals)),
                                 "size": k, **_score(g, ow, ov)})
    out = pd.DataFrame(rows).sort_values("velocity_index", ascending=False).reset_index(drop=True)
    out["share_of_deals"] = out["deals"] / len(d)
    return out


def write_icp(deals: pd.DataFrame, attributes: list[str], min_deals: int = 30) -> str:
    t = attribute_table(deals, attributes, min_deals)
    seg = segments(deals, attributes, 2, max(min_deals, 40))
    d = _prepare(deals)
    lines = [f"ICP brief from {len(d):,} deals ({d['won'].mean():.0%} overall win rate)", ""]
    lines.append("Go after (best value of each attribute, velocity vs average):")
    for a in attributes:
        r = t[t["attribute"] == a].iloc[0] if (t["attribute"] == a).any() else None
        if r is not None and r["velocity_index"] > 1.1:
            lines.append(f"  - {a}: {r['value']}  ({r['velocity_index']:.1f}x, win {r['win_rate']:.0%}, "
                         f"deal {r['avg_won_deal']:,.0f}, {r['avg_cycle_days']:.0f} days)")
    lines += ["", "Best two-attribute segments:"]
    for _, r in seg[seg["size"] == 2].head(3).iterrows():
        lines.append(f"  - {r['segment']}: {r['velocity_index']:.1f}x velocity, {r['deals']} deals, win {r['win_rate']:.0%}")
    lines += ["", "Deprioritise (velocity below half the average):"]
    worst = t[t["velocity_index"] < 0.5].sort_values("velocity_index")
    for _, r in worst.head(4).iterrows():
        lines.append(f"  - {r['attribute']}: {r['value']}  ({r['velocity_index']:.1f}x, win {r['win_rate']:.0%})")
    if worst.empty:
        lines.append("  - nothing is clearly below half the average")
    return "\n".join(lines)
