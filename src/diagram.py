import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(9, 4))
ax.axis("off")
ax.set_xlim(0, 100)
ax.set_ylim(0, 50)


def box(x, y, w, h, t, fc="#eef3fb", ec="#2b4c7e"):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.3", fc=fc, ec=ec, lw=1.3
        )
    )
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8)


def arr(x1, y1, x2, y2, t=""):
    ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="->", lw=1.2))
    if t:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.5, t, ha="center", fontsize=7)


box(1, 20, 13, 10, "CPU /\njejak alamat")
box(22, 30, 26, 14, "Pemecah alamat\ntag | index | offset", "#fff7e6", "#b36b00")
box(22, 6, 26, 18, "Array set (2-way)\n tag+valid+flag_pf | data\n komparator x2, LRU", "#eef3fb")
box(
    56,
    30,
    20,
    14,
    "Detektor stride\nlast_blk, last_stride,\nkonfirmasi >= 1",
    "#e8f6ec",
    "#1e7a3a",
)
box(82, 20, 16, 10, "Memori utama\n(penalti 100 sik.)", "#f2f2f2", "#555")

arr(14, 25, 22, 37, "alamat")
arr(35, 30, 35, 24, "index/tag")
arr(48, 37, 56, 37, "blok")
arr(66, 30, 48, 18, "prefetch blk+stride")
arr(48, 12, 82, 22, "miss / isi blok")

ax.text(
    50,
    48,
    "Desain usulan D: cache 2-way LRU + prefetcher stride terkonfirmasi",
    ha="center",
    fontsize=9,
    weight="bold",
)

plt.tight_layout()
plt.savefig(
    os.path.join(os.path.dirname(__file__), "..", "results", "blok.png"), dpi=150
)
