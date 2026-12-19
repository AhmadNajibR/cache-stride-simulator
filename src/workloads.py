import random

W = 4 

def sequential(n=4096, base=0):
    return [base + i * W for i in range(n)]

def random_uniform(n=4096, span=64 * 1024, seed=1):
    r = random.Random(seed)
    return [r.randrange(0, span // W) * W for _ in range(n)]

def strided_conflict(n=4096, stride_bytes=1024, span=16 * 1024):
    return [(i * stride_bytes) % span for i in range(n)]

def loop_working_set(n=4096, ws_bytes=768):
    a = [i * W for i in range(ws_bytes // W // 2)]
    b = [1024 + i * W for i in range(ws_bytes // W // 2)]
    trace = []

    while len(trace) < n:
        for x, y in zip(a, b):
            trace += [x, y]

    return trace[:n]

def matrix_column(n_rows=64, n_cols=64, repeat=1):
    trace = []
    for _ in range(repeat):
        for col in range(n_cols):
            for row in range(n_rows):
                trace.append((row * n_cols + col) * W)
    return trace

def mixed(n=4096, seed=7):
    s = sequential(n // 2, 0)
    r = random_uniform(n // 2, seed=seed)
    out = []

    for x, y in zip(
        s, r
    ):
        out += [x, y]

    return out

ALL = {
    "sequential": sequential,
    "random": random_uniform,
    "strided_conflict": strided_conflict,
    "loop_2arrays": loop_working_set,
    "matrix_column": matrix_column,
    "mixed": mixed,
}
