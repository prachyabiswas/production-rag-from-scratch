"""Problem C3: when the first two clauses are close, give both of them cases."""
from legalrag.retrieve import CASE_OUT, quoted


def split_places(retriever, question, laws, as_of, k=5, margin=1.0):
    first, second = laws[0], laws[1] if len(laws) > 1 else None
    close = second and first.get("rerank", 0) - second.get("rerank", -99) < margin
    plan = [(first, 3), (second, 2)] if close else [(first, k)]
    out, seen = [], set()
    for law, places in plan:
        vec = retriever.embed.query(f"{question}\n{law['text']}")
        keys = quoted(retriever.lineage.history(law["key"]))
        where = (f'decided <= {as_of} and treatment == "good" '
                 f'and array_contains_any(refs, {keys})')
        for c in retriever.store.exact("cases", vec, where, k, CASE_OUT):
            if c["id"] not in seen and places > 0:
                seen.add(c["id"]); out.append(c); places -= 1
    return out
