import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))


@pytest.fixture(scope="session")
def system():
    """The real index, models and lineage: (retriever, parents)."""
    if not pathlib.Path("data/legal.db").exists():
        pytest.skip("run scripts/get_models.py and scripts/build_index.py first")
    from legalrag.embed import Embedder, Reranker
    from legalrag.lineage import Lineage
    from legalrag.retrieve import Retriever
    from legalrag.store import Store
    lineage = Lineage(json.load(open("data/lineage.json")))
    r = Retriever(Store("data/legal.db"), Embedder(), Reranker(), lineage)
    return r, json.load(open("data/parents.json"))
