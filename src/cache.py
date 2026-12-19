from collections import OrderedDict

HIT_TIME = 1
MISS_PENALTY = 100


class Cache:
    def __init__(self, size_bytes=1024, block_bytes=16, ways=1, prefetch="none"):
        for v in (size_bytes, block_bytes, ways):
            if v <= 0 or v & (v - 1):
                raise ValueError("size, block, ways harus pangkat dua > 0")
        if size_bytes < block_bytes * ways:
            raise ValueError("ukuran cache < block * ways")
        if prefetch not in ("none", "nextline", "stride"):
            raise ValueError("prefetch tidak dikenal")

        self.size, self.block, self.ways, self.prefetch = (
            size_bytes,
            block_bytes,
            ways,
            prefetch,
        )
        self.num_sets = size_bytes // (block_bytes * ways)
        self.offset_bits = block_bytes.bit_length() - 1
        self.index_bits = self.num_sets.bit_length() - 1

        self.sets = [OrderedDict() for _ in range(self.num_sets)]
        self.reset_stats()
        self._last_block = None
        self._last_stride = None
        self._confirm = 0

    def reset_stats(self):
        self.accesses = self.hits = self.misses = 0
        self.prefetches = self.useful_prefetches = self.polluting = 0

    # pemetaan alamat
    def split(self, addr):
        if addr < 0:
            raise ValueError("alamat negatif")
        blk = addr >> self.offset_bits
        return blk >> self.index_bits, blk & (self.num_sets - 1), blk  # tag, index, block no.

    def _insert(self, blk, prefetched):
        tag, idx = blk >> self.index_bits, blk & (self.num_sets - 1)
        s = self.sets[idx]
        if tag in s:
            return False
        if len(s) >= self.ways:
            _, was_pf = s.popitem(last=False) 
            if was_pf: 
                self.polluting += 1
        s[tag] = prefetched
        return True

    def _do_prefetch(self, blk):
        if blk < 0:
            return
        tag, idx = blk >> self.index_bits, blk & (self.num_sets - 1)
        if tag not in self.sets[idx]:
            self.prefetches += 1
            self._insert(blk, True)

    def access(self, addr):
        tag, idx, blk = self.split(addr)
        s = self.sets[idx]
        self.accesses += 1

        if tag in s:
            self.hits += 1
            if s[tag]:
                self.useful_prefetches += 1
                s[tag] = False
            s.move_to_end(tag)
            hit = True
        else:
            self.misses += 1
            self._insert(blk, False)
            hit = False

        self._prefetch_logic(blk, hit)
        return hit

    def _prefetch_logic(self, blk, hit):
        if self.prefetch == "nextline":
            if not hit:
                self._do_prefetch(blk + 1)
        elif self.prefetch == "stride":
            if self._last_block is not None and blk != self._last_block:
                stride = blk - self._last_block
                self._confirm = self._confirm + 1 if stride == self._last_stride else 0
                self._last_stride = stride
                if self._confirm >= 1:
                    self._do_prefetch(blk + stride)
            self._last_block = blk

    def run(self, trace):
        for a in trace:
            self.access(a)
        return self.stats()

    # metrik 
    def stats(self):
        n = self.accesses or 1
        hr = self.hits / n
        amat = HIT_TIME + (1 - hr) * MISS_PENALTY
        return dict(
            accesses=self.accesses,
            hits=self.hits,
            misses=self.misses,
            hit_rate=hr,
            amat=amat,
            prefetches=self.prefetches,
            useful_pf=self.useful_prefetches,
            pollution=self.polluting,
            mem_traffic_blocks=self.misses + self.prefetches,
        )

    def cost(self):
        addr_bits = 32
        tag_bits = addr_bits - self.index_bits - self.offset_bits
        lines = self.num_sets * self.ways
        lru_bits = self.num_sets * (
            self.ways * (self.ways - 1).bit_length() if self.ways > 1 else 0
        )
        meta = lines * (tag_bits + 1) + lru_bits
        if self.prefetch == "nextline":
            meta += 1
        if self.prefetch == "stride":
            meta += 32 + 32 + 2
        return dict(
            tag_bits=tag_bits,
            metadata_bits=meta,
            comparators=self.ways,
            data_bits=self.size * 8,
        )
