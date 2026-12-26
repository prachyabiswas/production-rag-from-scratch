#!/bin/sh
# Rebuild and measure everything from nothing. Run it from the main folder.
# About half an hour on two processor cores.
set -e
export EMBED_DIR="${EMBED_DIR:-$PWD/models/minilm}" RERANK_DIR="${RERANK_DIR:-$PWD/models/reranker}"
mkdir -p data results
python scripts/build_index.py          # PDFs, chunks, vectors, two collections
python scripts/train_injection.py      # the small guard model  -> results/guard.json
python -m pytest -q                    # every test
python scripts/gate.py                 # the release gate       -> compares with results/gate.json
python scripts/ablation.py             # the main experiments   -> results/ablation.json
python scripts/small_experiments.py    # timings, privacy, budget -> results/small.json
python scripts/hnsw_dial.py            # speed against recall   -> results/hnsw.json
python scripts/bad_scans.py            # scans and OCR          -> results/scans.json
python solutions/run_all.py            # problems C1 to C6      -> results/solutions.json
