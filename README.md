# Cache Memori Adaptif: Set-Associative + Detektor Stride Terkonfirmasi

Project Akhir **Organisasi dan Arsitektur Komputer** — Informatika, Fakultas Teknik, Universitas Bengkulu.

Simulator cache berbasis jejak alamat (*trace-driven*) yang ditulis dengan Python. Project ini membandingkan
beberapa desain cache pada enam beban kerja (*workload*), lalu mengukur hit rate, AMAT model, trafik memori,
polusi prefetch, dan biaya relatif.

> **Pertanyaan pemantik:** bagaimana cache dirancang ulang agar lebih efektif untuk beban kerja tertentu
> dengan sumber daya terbatas?

## Ringkasan

| Desain | Organisasi | Peran |
|---|---|---|
| **A** | Direct-mapped, tanpa prefetch | Baseline |
| **B** | 2-way set-associative, LRU | Alternatif pemetaan |
| **C** | B + prefetch next-line | Usulan awal (direvisi) |
| **D** | B + detektor stride terkonfirmasi | Usulan final |

**Kontribusi desain:** prefetch stride baru aktif setelah dua selisih blok yang sama (gerbang konfirmasi),
sehingga akses acak tidak memicu prefetch. Setiap baris cache menyimpan tanda prefetch agar *polusi cache*
dapat diukur.

Semua desain memakai kapasitas data 1 KiB, blok 16 byte, dan alamat 32 bit.

## Temuan utama

| Workload | A (DM) | B (2-way) | C (+next-line) | D (+stride) |
|---|---|---|---|---|
| sequential | 75,00% | 75,00% | 87,50% | **99,93%** |
| random | 1,66% | 1,71% | 1,46% | 1,71% |
| strided_conflict | 0,00% | 0,00% | 0,00% | **81,25%** |
| loop_2arrays | 0,00% | **98,83%** | 99,41% | 98,83% |
| matrix_column | 0,00% | 0,00% | 0,00% | **95,31%** |
| mixed | 37,82% | 38,53% | 44,46% | 38,53% |

*(hit rate; hasil lengkap termasuk AMAT, trafik, dan polusi ada di `results/results.csv`)*

- 2-way mengatasi miss konflik (`loop_2arrays`: 0% → 98,83%) tetapi tidak membantu pola lain.
- Next-line (C) merugikan akses acak dan melompat: trafik memori berlipat dan polusi ribuan blok.
- Detektor stride (D) menurunkan AMAT `matrix_column` dari 101 ke 5,69 siklus tanpa polusi pada akses acak.
- Kelemahan: pada `mixed`, D tidak lebih baik dari B karena detektor hanya melacak satu aliran.

## Struktur repositori

```
.
├── src/
│   ├── cache.py          # model cache (pemetaan, LRU, prefetch, metrik, biaya)
│   ├── workloads.py      # 6 pembangkit jejak alamat (seed tetap)
│   ├── experiments.py    # eksperimen 4 desain x 6 workload -> results/results.csv
│   ├── sweep.py          # analisis sensitivitas (jumlah way dan kapasitas)
│   ├── plot.py           # grafik AMAT -> results/amat.png
│   └── diagram.py        # diagram blok -> results/blok.png
├── tests/
│   └── test_cache.py     # 12 uji fungsional (termasuk kasus batas)
├── results/              # keluaran eksperimen (CSV, teks, gambar)
└── README.md
```

## Kebutuhan

- Python 3.8 atau lebih baru
- `matplotlib` hanya untuk `plot.py` dan `diagram.py` (simulator dan tes **tidak** membutuhkannya)

```bash
pip install matplotlib
```

## Cara menjalankan

Jalankan semua perintah dari folder utama repositori.

```bash
# 1. Uji fungsional (12 skenario) — harus menampilkan "OK"
python3 tests/test_cache.py

# 2. Eksperimen utama: tabel metrik + results/results.csv
python3 src/experiments.py

# 3. Analisis sensitivitas
python3 src/sweep.py

# 4. Grafik dan diagram (opsional, butuh matplotlib)
python3 src/plot.py
python3 src/diagram.py
```

Di Windows, gunakan `python` sebagai pengganti `python3` bila perlu.

## Memakai simulator sendiri

```python
import sys; sys.path.insert(0, "src")
from cache import Cache
import workloads as W

c = Cache(size_bytes=1024, block_bytes=16, ways=2, prefetch="stride")
print(c.run(W.matrix_column()))   # hit_rate, amat, trafik, polusi, dst.
print(c.cost())                    # bit metadata dan jumlah komparator
```

| Parameter | Nilai |
|---|---|
| `size_bytes`, `block_bytes`, `ways` | pangkat dua (> 0) |
| `prefetch` | `"none"`, `"nextline"`, atau `"stride"` |

Konfigurasi atau alamat yang tidak valid memunculkan `ValueError`.

## Asumsi dan batas model

- Hanya operasi **baca**; operasi tulis, TLB, dan bus tidak dimodelkan.
- Hit = 1 siklus dan penalti miss = 100 siklus adalah **parameter model**, bukan waktu fisik, dan belum
  divalidasi pada perangkat keras.
- Prefetch dianggap tiba tepat waktu, sehingga manfaatnya merupakan batas atas.
- Biaya relatif = jumlah bit metadata (tag, valid, LRU, status prefetcher) dan jumlah komparator.
- Workload bersifat sintetis; belum memakai jejak dari program nyata.

## Metrik

| Metrik | Arti |
|---|---|
| Hit rate | Persentase akses yang ditemukan di cache |
| AMAT model | `1 + miss rate x 100` siklus |
| Trafik memori | Jumlah blok yang diambil dari memori (miss + prefetch) |
| Polusi prefetch | Blok hasil prefetch yang terbuang tanpa pernah dipakai |
| Biaya relatif | Bit metadata dan jumlah komparator |

## Referensi

- Mittal, S. (2016). A survey of recent prefetching techniques for processor caches. *ACM Computing Surveys*, 49(2), Art. 35. https://doi.org/10.1145/2907071
- Bakhshalipour, M., dkk. (2020). A survey on recent hardware data prefetching approaches with an emphasis on servers. arXiv:2009.00715.
- Bakhshalipour, M., dkk. (2019). Evaluation of hardware data prefetchers on server processors. *ACM Computing Surveys*, 52(3). https://doi.org/10.1145/3312740
- Hennessy, J. L., & Patterson, D. A. (2019). *Computer Architecture: A Quantitative Approach* (6th ed.). Morgan Kaufmann.

## Penggunaan AI generatif

Draf awal kode, pengujian, dan laporan dibantu Claude (Anthropic). Seluruh eksperimen dijalankan ulang dan
diverifikasi oleh anggota kelompok.

## Tim

| Peran | Nama | NPM |
|---|---|---|
| Architecture designer | [nama] | [NPM] |
| Simulation engineer | [nama] | [NPM] |
| Performance analyst | [nama] | [NPM] |

Dosen pengampu: [nama dosen]

## Lisensi

[Pilih lisensi, misalnya MIT, atau tulis "Hak cipta untuk keperluan akademik".]
