import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from cache import Cache
import workloads as W

OUT = os.path.join(os.path.dirname(__file__), "..", "results")
SIZE, BLOCK = 1024, 16

DESIGNS = {
    "A_baseline_DM": dict(ways=1, prefetch="none"),
    "B_2way_LRU": dict(ways=2, prefetch="none"),
    "C_2way+nextline(rev0)": dict(ways=2, prefetch="nextline"),
    "D_2way+stride(final)": dict(ways=2, prefetch="stride"),
}


def run_all():
    rows = []
    for wn, wf in W.ALL.items():
        trace = wf()
        for dn, cfg in DESIGNS.items():
            c = Cache(SIZE, BLOCK, **cfg)
            s = c.run(trace)
            k = c.cost()
            rows.append(
                dict(
                    workload=wn,
                    design=dn,
                    **{
                        a: round(b, 4) if isinstance(b, float) else b
                        for a, b in s.items()
                    },
                    metadata_bits=k["metadata_bits"],
                    comparators=k["comparators"],
                )
            )
    return rows


if __name__ == "__main__":
    rows = run_all()
    os.makedirs(OUT, exist_ok=True)

    with open(os.path.join(OUT, "results.csv"), "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(
        f"{'workload':18}{'design':24}{'hit%':>7}{'AMAT':>8}"
        f"{'traffic':>9}{'pf':>6}{'useful':>7}{'pollut':>7}{'meta_bits':>10}"
    )
    for r in rows:
        print(
            f"{r['workload']:18}{r['design']:24}"
            f"{r['hit_rate'] * 100:7.2f}{r['amat']:8.2f}"
            f"{r['mem_traffic_blocks']:9}{r['prefetches']:6}"
            f"{r['useful_pf']:7}{r['pollution']:7}"
            f"{r['metadata_bits']:10}"
        )
