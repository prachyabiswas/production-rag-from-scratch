# 6. Vector indexes and Milvus

*Comparing a question with every vector is exact and slow. An index is fast and slightly wrong. You must know by how much.*

**After this chapter you can**

- estimate the memory and the work of a vector search
- turn the HNSW dial and read its effect
- avoid the filter trap that silently returns nothing

## The cost of being exact

With $`N`$ vectors of $`d`$ numbers, an exact search multiplies $`N\cdot d`$ pairs. For the 600 cases here this is nothing. For 2 million chunks with 384 dimensions it is 768 million multiplications for one question. That is why vector databases use approximate indexes.

## HNSW in one page

**HNSW** stands for Hierarchical Navigable Small World ([Malkov and Yashunin, 2016](https://arxiv.org/abs/1603.09320)). Think of a road network. The top layer has a few motorways, the bottom layer has every street. The search enters at the top, always walks to the neighbour that is closest to the question, goes down a layer when no neighbour is closer, and continues.

![HNSW: sparse layers on top, all points at the bottom](images/hnsw.svg)

*A search visits a few dozen points instead of all of them.*

Three numbers control it.

| Parameter | Meaning | Higher value |
|---|---|---|
| `M` | Links per point | Better recall, more memory |
| `efConstruction` | Care taken while building | Better graph, slower build |
| `ef` | Candidates kept while searching | Better recall, slower search. You can change it at any time |

**Recall@10** of an index is the share of the true ten nearest neighbours that it returns.

![Recall against search time](images/hnsw_dial.svg)

*20,000 case vectors, M = 16, measured with the hnswlib library on one processor core. Each dot is one value of ef. The dashed line is exact search.*

At ef = 200 the index finds everything that the exact search finds, about seven times faster. At ef = 10 it is faster still and misses more than a quarter. But look at the right side as well: an exact search over 20,000 vectors takes less than two milliseconds. At this size you do not need an index at all.

#### Worked example: How much memory does it need?

Each number takes 4 bytes. In the bottom layer each point has up to $`2M`$ links of 4 bytes. The upper layers add little. So

```math
\text{bytes per vector}\approx 4d+8M
```

For $`d=384`$ and $`M=16`$: $`1536+128=1664`$ bytes. Two million chunks need about $`3.3`$ GB of memory.

For $`d=1536`$: $`6144+128=6272`$ bytes, or $`12.5`$ GB. Four times the dimension costs almost four times the memory. This is a good reason to test small models first.

## The filter trap

Our design searches cases with a filter: only cases that cite this rule. A filter makes an approximate index unreliable. The walk through the graph may never meet the few points that pass the filter, and the search ends with too few results, or none. No error is raised.

> [!NOTE]
> **Measured.** In Milvus Lite 3.2.2 we looked up each of the 48 clauses by vector search with a filter on the clause number. **3 of 48 searches returned nothing**, although a plain query found every clause. For cases behind the lineage filter, the index returned 96.8% of what an exact search found.

This bug was found while this code was being written, by a test that looked up every clause. The repair is simple. When a filter is narrow, let the database return everything that passes, and rank those rows exactly.

[`legalrag/store.py`](../legalrag/store.py): Filter first, then rank every survivor. A few thousand rows take milliseconds.

<!-- from: legalrag/store.py -->
```python
class Store:  # shown in part
    def exact(self, name, vector, where, k, out=("text",), limit=5000):
        """Filter first, then rank every survivor. Use it when the filter is narrow: an
        approximate index can miss rows, or return none at all, when few rows pass."""
        rows = self.db.query(name, filter=where, limit=limit,
                             output_fields=["id", "dense", *out])
        if not rows:
            return []
        score = np.array([r.pop("dense") for r in rows], dtype=np.float32) @ vector
        return [rows[i] | {"score": float(score[i])} for i in np.argsort(-score)[:k]]
```

Large Milvus installations have better strategies for filtered search. Do not trust them without a test. Compare the filtered index with the exact answer on your own data.

## Milvus in six words

| Word | Meaning | In our system |
|---|---|---|
| Collection | A table for one kind of thing | `laws`, `cases` |
| Field | A column: text, number, array or vector | `clause`, `refs`, `dense` |
| Function | Computes one field from another | BM25 turns text into a sparse vector |
| Index | The search structure of one vector field | HNSW for dense, inverted for sparse |
| Load | Bring a collection into memory. Searching an unloaded collection fails | At start-up |
| Alias | A second name that can be moved | `laws_live` ([chapter 19](19_deployment.md)) |

We run **one** Milvus database with **two collections**, one for laws and one for cases. PostgreSQL holds the original data.

The keyword index lives in the same collection as the vectors, because Milvus can compute BM25 itself. Older pages in the Milvus documentation say that the small embedded version, Milvus Lite, lacks this feature ([Milvus documentation](https://milvus.io/docs/v2.5.x/full_text_search_with_milvus.md)). Version 3.2.2, which this project uses, has it.

[`legalrag/store.py`](../legalrag/store.py): One schema function serves both collections.

<!-- from: legalrag/store.py -->
```python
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

class Store:  # shown in part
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
```

`refs` deserves a second look. For a case it holds the clauses that the case cites, each with its edition: `["2020:5.1"]`. One filter on this field is the bridge between the two collections.

## Three small facts that save a day

- **Small data does not need HNSW.** Below some tens of thousands of rows, an exact index (`FLAT`) is fast enough and never wrong.
- **Raw scores differ between systems.** Milvus Lite returns BM25 scores as negative numbers. Compare ranks, not scores. [Chapter 7](07_fusion_and_reranking.md) explains how.
- **The metric must match the model.** If the model was trained for cosine similarity, build the index with cosine.

### Check yourself

1. You double `ef`. Do you have to rebuild the index?
2. How much memory do 5 million vectors with 768 dimensions and M = 16 need?
3. A filtered search returns two results instead of five. Name two possible reasons.

<details>
<summary>Answers</summary>

1. No, only M and efConstruction are fixed at build time.
2. 4 × 768 + 128 = 3,200 bytes, times 5 million = 16 GB.
3. Only two rows pass the filter, or the approximate search missed the others. Compare with an exact query.

</details>

---

Previous: [Keyword search and identifiers](05_keyword_search.md) · [All chapters](README.md) · Next: [Fusion and reranking](07_fusion_and_reranking.md)
