import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from cache import Cache
import workloads as W

print("Sweep asosiatif (1 KiB, blok 16, tanpa prefetch) - hit rate %")
for ways in (1, 2, 4, 8):
    print(
        ways,
        [round(Cache(1024, 16, ways).run(f())["hit_rate"] * 100, 2)
         for f in W.ALL.values()],
    )

print("Sweep kapasitas, workload random, 2-way, tanpa prefetch - hit rate %")
for size in (512, 1024, 4096, 16384, 65536):
    print(
        size,
        round(Cache(size, 16, 2).run(W.random_uniform())["hit_rate"] * 100, 2),
    )
