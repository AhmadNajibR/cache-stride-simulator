import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = os.path.join(os.path.dirname(__file__), "..", "results")
rows = list(csv.DictReader(open(os.path.join(d, "results.csv"))))
wls = list(dict.fromkeys(r["workload"] for r in rows))
des = list(dict.fromkeys(r["design"] for r in rows))

fig, ax = plt.subplots(figsize=(9, 4.2))
w = 0.2
for i, dn in enumerate(des):
    values = [
        float(
            next(
                r for r in rows
                if r["workload"] == x and r["design"] == dn
            )["amat"]
        )
        for x in wls
    ]
    positions = [j + i * w for j in range(len(wls))]
    ax.bar(positions, values, w, label=dn)

ax.set_xticks([j + 1.5 * w for j in range(len(wls))])
ax.set_xticklabels(wls, rotation=15)
ax.set_ylabel("AMAT model (siklus)")
ax.set_title("AMAT per workload (lebih rendah = lebih baik)")
ax.legend(fontsize=7)

plt.tight_layout()
plt.savefig(os.path.join(d, "amat.png"), dpi=150)
