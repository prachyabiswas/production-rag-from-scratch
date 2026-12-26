"""Milvus: one database, two collections, each with a dense and a keyword index."""
import os

import numpy as np
from pymilvus import (AnnSearchRequest, DataType, Function, FunctionType, MilvusClient,
                      RRFRanker)

COMMON = [("text", DataType.VARCHAR, {"max_length": 8000}),
          ("sparse_text", DataType.VARCHAR,
           {"max_length": 9000, "enable_analyzer": True}),
          ("edition", DataType.INT64, {}),
          ("refs", DataType.ARRAY,
           {"element_type": DataType.VARCHAR, "max_capacity": 64, "max_length": 32})]
LAW = [("parent_id", DataType.VARCHAR, {"max_length": 64}),
       ("clause", DataType.VARCHAR, {"max_length": 16}),
       ("key", DataType.VARCHAR, {"max_length": 32}),
       ("valid_from", DataType.INT64, {}), ("valid_to", DataType.INT64, {})]
CASE = [("name", DataType.VARCHAR, {"max_length": 200}),
        ("decided", DataType.INT64, {}),
        ("outcome", DataType.VARCHAR, {"max_length": 32}),
        ("treatment", DataType.VARCHAR, {"max_length": 32})]


class Store:
    def __init__(self, uri=None, dim=384):           # a file, or http://localhost:19530
        uri = uri or os.getenv("MILVUS_URI") or "data/legal.db"
        self.db, self.dim = MilvusClient(uri), dim
        for name in self.db.list_collections():      # only loaded ones can be searched
            self.db.load_collection(name)

    def create(self, name, extra):
        if self.db.has_collection(name):
            self.db.drop_collection(name)
        s = self.db.create_schema(auto_id=False, enable_dynamic_field=False)
        s.add_field("id", DataType.VARCHAR, is_primary=True, max_length=64)
        for field, kind, opts in COMMON + extra:
            s.add_field(field, kind, **opts)
        s.add_field("dense", DataType.FLOAT_VECTOR, dim=self.dim)
        s.add_field("sparse", DataType.SPARSE_FLOAT_VECTOR)
        s.add_function(Function(
            name="bm25", function_type=FunctionType.BM25,
            input_field_names=["sparse_text"], output_field_names=["sparse"]))
        ix = self.db.prepare_index_params()
        ix.add_index("dense", index_type="HNSW", metric_type="COSINE",
                     params={"M": 16, "efConstruction": 200})
        ix.add_index("sparse", index_type="SPARSE_INVERTED_INDEX", metric_type="BM25")
        self.db.create_collection(name, schema=s, index_params=ix)

    def load(self, name, rows, vectors, batch=500):
        keep = [f["name"] for f in self.db.describe_collection(name)["fields"]
                if f["name"] not in ("dense", "sparse")]
        data = [{k: r[k] for k in keep} | {"dense": v.tolist()}
                for r, v in zip(rows, vectors)]
        for i in range(0, len(data), batch):
            self.db.insert(name, data[i:i + batch])

    def publish(self, alias, collection):
        """Point a live name at a new collection in one step. The old one stays."""
        move = (self.db.alter_alias if self.db.has_collection(alias)
                else self.db.create_alias)
        move(collection_name=collection, alias=alias)

    def search(self, name, vector, words, k, where="", mode="hybrid", out=("text",)):
        """mode: dense, sparse or hybrid. Hybrid merges the two rankings with RRF."""
        out, depth = list(out), max(4 * k, 20)
        if mode == "hybrid":
            reqs = [AnnSearchRequest([vector.tolist()], "dense", {}, depth, expr=where),
                    AnnSearchRequest([words], "sparse", {}, depth, expr=where)]
            hits = self.db.hybrid_search(name, reqs, RRFRanker(60), limit=k,
                                         output_fields=out)
        else:
            data = [vector.tolist()] if mode == "dense" else [words]
            hits = self.db.search(name, data, anns_field=mode, limit=k, filter=where,
                                  output_fields=out)
        return [{"id": h["id"], "score": h["distance"], **h["entity"]} for h in hits[0]]

    def exact(self, name, vector, where, k, out=("text",), limit=5000):
        """Filter first, then rank every survivor. Use it when the filter is narrow: an
        approximate index can miss rows, or return none at all, when few rows pass."""
        rows = self.db.query(name, filter=where, limit=limit,
                             output_fields=["id", "dense", *out])
        if not rows:
            return []
        score = np.array([r.pop("dense") for r in rows], dtype=np.float32) @ vector
        return [rows[i] | {"score": float(score[i])} for i in np.argsort(-score)[:k]]

    def fetch(self, name, ids, out):
        """Exact lookup by id, returned in the order asked for."""
        if not ids:
            return []
        rows = self.db.get(name, ids=list(ids), output_fields=["id", *out])
        by_id = {r["id"]: r for r in rows}
        return [by_id[i] for i in ids if i in by_id]
