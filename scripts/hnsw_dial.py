"""HNSW is a dial between speed and recall. Measure it on your own vectors."""
import json
import pathlib
import sys
import time

import hnswlib
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from legalrag import corpus
from legalrag.embed import Embedder

N, K = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000, 10
cache = pathlib.Path(f"data/case_vecs_{N}.npy")
embed = Embedder()
if not cache.exists():
    texts = [c["text"] for c in corpus.make_cases(N, seed=11)]
    order = np.argsort([len(t) for t in texts])               # similar lengths together: less padding
    V = np.empty((N, 384), np.float32)
    V[order] = embed([texts[i] for i in order])
    np.save(cache, V)
V = np.load(cache)
Q = embed([g["q"] for g in corpus.golden() if g["kind"] in ("plain", "multi")])
t = time.perf_counter()
exact = [np.argsort(-(V @ q))[:K] for q in Q]
flat_ms = (time.perf_counter() - t) / len(Q) * 1e3
out = {"n": N, "k": K, "flat_ms": flat_ms, "rows": []}
for M in (8, 16, 32):
    ix = hnswlib.Index(space="ip", dim=384)
    t = time.perf_counter()
    ix.init_index(N, ef_construction=200, M=M, random_seed=1); ix.set_num_threads(1); ix.add_items(V)
    build = time.perf_counter() - t
    for ef in (10, 20, 50, 100, 200, 400):
        ix.set_ef(ef)
        t = time.perf_counter()
        got = [ix.knn_query(q, k=K)[0][0] for q in Q]
        ms = (time.perf_counter() - t) / len(Q) * 1e3
        # compare by score, so that exact ties count as found
        rec = np.mean([np.mean((V[g] @ q) >= (V[e[-1]] @ q) - 1e-6) for g, e, q in zip(got, exact, Q)])
        out["rows"].append({"M": M, "ef": ef, "recall": float(rec), "ms": ms, "build_s": build})
        print(out["rows"][-1])
pathlib.Path("results/hnsw.json").write_text(json.dumps(out, indent=1))
print("flat ms", flat_ms)
