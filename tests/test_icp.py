import pandas as pd
import pytest

from icp import attribute_table, segments, write_icp
from icp.synth import make

ATTRS = ["industry", "company_size", "source", "region"]


@pytest.fixture(scope="module")
def deals():
    return make()


def test_finds_the_planted_icp(deals):
    t = attribute_table(deals, ATTRS)
    best = {a: t[t.attribute == a].iloc[0]["value"] for a in ATTRS[:3]}
    assert best["industry"] in {"fintech", "d2c"}
    assert best["company_size"] == "51-200"
    assert best["source"] in {"referral", "inbound"}


def test_bad_fit_segments_rank_low(deals):
    t = attribute_table(deals, ["industry", "company_size"]).set_index("value")
    assert t.loc["agency", "velocity_index"] < 1 and t.loc["1-10", "velocity_index"] < 1


def test_shrinkage_pulls_tiny_segments_toward_average():
    d = pd.DataFrame({"outcome": ["won"] * 3 + ["lost"] * 97, "industry": ["x"] * 3 + ["y"] * 97,
                      "amount": 100.0, "cycle_days": 10})
    t = attribute_table(d, ["industry"], min_deals=1).set_index("value")
    assert t.loc["x", "win_rate"] < 0.35  # raw rate is 100%


def test_segments_respect_min_deals(deals):
    s = segments(deals, ATTRS, min_deals=80)
    assert s["deals"].min() >= 80 and set(s["size"]) == {1, 2}


def test_brief_mentions_go_and_avoid(deals):
    text = write_icp(deals, ATTRS)
    assert "Go after" in text and "Deprioritise" in text and "51-200" in text
