"""CLI: python -m icp analyse deals.csv --attributes industry company_size source region"""
import argparse
import sys

import pandas as pd

from .core import attribute_table, segments, write_icp


def main(argv=None):
    p = argparse.ArgumentParser(prog="icp", description="ICP discovery from deal history")
    sub = p.add_subparsers(dest="cmd", required=True)
    a_ = sub.add_parser("analyse")
    a_.add_argument("csv")
    a_.add_argument("--attributes", nargs="+", default=["industry", "company_size", "source", "region"])
    a_.add_argument("--min-deals", type=int, default=30)
    a_.add_argument("--out", help="write the segment table to CSV")
    s = sub.add_parser("sample"); s.add_argument("out")
    a = p.parse_args(argv)
    if a.cmd == "sample":
        from .synth import make
        make().to_csv(a.out, index=False)
        print(f"wrote {a.out}")
        return 0
    deals = pd.read_csv(a.csv)
    print(write_icp(deals, a.attributes, a.min_deals), "\n")
    t = attribute_table(deals, a.attributes, a.min_deals)
    cols = ["attribute", "value", "deals", "win_rate", "avg_won_deal", "avg_cycle_days", "velocity_index"]
    print(t[cols].to_string(index=False, float_format=lambda v: f"{v:,.2f}"))
    if a.out:
        segments(deals, a.attributes).to_csv(a.out, index=False)
        print(f"\nwrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
