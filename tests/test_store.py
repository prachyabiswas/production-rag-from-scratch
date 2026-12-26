import numpy as np
import pytest

from legalrag.ids import searchable
from legalrag.store import LAW, Store

ROW = {"edition": 2026, "refs": [], "parent_id": "p", "clause": "1.1", "key": "2026:1.1", "valid_from": 1, "valid_to": 9}


@pytest.fixture()
def store(tmp_path):
    return Store(str(tmp_path / "small.db"), dim=4)


def test_publish_moves_the_live_name(store):
    v = np.array([1, 0, 0, 0], np.float32)
    for version in ("v7", "v8"):
        store.create(f"laws_{version}", LAW)
        store.load(f"laws_{version}", [ROW | {"id": "a", "sparse_text": "x", "text": version}], [v])
        store.publish("laws_live", f"laws_{version}")
        assert store.exact("laws_live", v, "edition == 2026", 1)[0]["text"] == version


def test_only_identifier_tokens_tell_5_3_from_3_5(store):
    docs = ["clause 5.3 text about jobs", "clause 3.5 text about jobs"]

    def search(prepare):
        store.create("t", LAW)
        store.load("t", [ROW | {"id": str(i), "text": d, "sparse_text": prepare(d)} for i, d in enumerate(docs)],
                   np.eye(4, dtype=np.float32)[:2])
        return store.search("t", np.ones(4, np.float32), prepare("clause 5.3"), 2, mode="sparse")
    plain, marked = search(lambda s: s), search(searchable)
    assert plain[0]["score"] == plain[1]["score"]                 # a tie: the default tokenizer is blind
    assert marked[0]["text"] == docs[0] and marked[0]["score"] != marked[1]["score"]


def test_exact_search_returns_every_row_behind_a_narrow_filter(store):
    store.create("t", LAW)
    rows = [ROW | {"id": f"{i:03d}", "text": "x", "sparse_text": "x", "clause": f"1.{i}"} for i in range(200)]
    store.load("t", rows, np.random.default_rng(0).normal(size=(200, 4)).astype(np.float32))
    for i in range(0, 200, 7):
        assert len(store.exact("t", np.ones(4, np.float32), f'clause == "1.{i}"', 3)) == 1


def test_the_address_can_come_from_the_environment(tmp_path, monkeypatch):
    """The same code fills a file on a laptop and a server in production."""
    monkeypatch.setenv("MILVUS_URI", str(tmp_path / "elsewhere.db"))
    Store(dim=4).create("laws", LAW)
    assert (tmp_path / "elsewhere.db").exists()
