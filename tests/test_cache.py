import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from cache import Cache

class T(unittest.TestCase):
    def test1_cold_miss_then_hit_same_block(self):
        c = Cache(256, 16, 1)
        self.assertFalse(c.access(0))
        self.assertTrue(c.access(4))
        self.assertTrue(c.access(15))

    def test2_boundary_block_edge(self):
        c = Cache(256, 16, 1)
        c.access(15)
        self.assertFalse(c.access(16))

    def test3_direct_mapped_conflict(self):
        c = Cache(256, 16, 1)
        c.access(0)
        c.access(256)
        self.assertFalse(c.access(0))

    def test4_2way_removes_conflict(self):
        c = Cache(256, 16, 2)
        c.access(0)
        c.access(128)
        self.assertTrue(c.access(0))
        self.assertTrue(c.access(128))

    def test5_lru_eviction_order(self):
        c = Cache(64, 16, 2)
        c.access(0)
        c.access(32)
        c.access(0)
        c.access(64)
        self.assertTrue(c.access(0))
        self.assertFalse(c.access(32))

    def test6_address_split(self):
        c = Cache(1024, 16, 1)
        tag, idx, _ = c.split(0x12345)
        self.assertEqual((idx, tag), ((0x12345 >> 4) & 63, 0x12345 >> 10))

    def test7_invalid_config_rejected(self):
        with self.assertRaises(ValueError):
            Cache(1000, 16, 1)
        with self.assertRaises(ValueError):
            Cache(16, 16, 2)

    def test8_negative_address_rejected(self):
        with self.assertRaises(ValueError):
            Cache(256, 16, 1).access(-4)

    def test9_empty_trace(self):
        s = Cache(256, 16, 1).run([])
        self.assertEqual(s["accesses"], 0)

    def test10_nextline_prefetch_helps_sequential(self):
        c = Cache(256, 16, 1, "nextline")
        s = c.run([i * 4 for i in range(256)])
        self.assertAlmostEqual(s["hit_rate"], 0.875)

    def test11_stride_prefetch_needs_confirmation(self):
        c = Cache(1024, 16, 2, "stride")
        c.access(0)
        c.access(400)
        self.assertEqual(c.prefetches, 0)

    def test12_hits_plus_misses(self):
        from workloads import random_uniform

        c = Cache(512, 16, 2, "stride")
        s = c.run(random_uniform(1000))
        self.assertEqual(s["hits"] + s["misses"], s["accesses"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
