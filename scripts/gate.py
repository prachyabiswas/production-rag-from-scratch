"""The release gate: run the golden questions and stop the release when a number falls.

    python scripts/gate.py            # compare with the floors and with results/gate.json
    python scripts/gate.py --accept   # the new numbers become the ones to beat"""
import json
import os
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from legalrag import corpus
from legalrag.context import assemble
from legalrag.embed import Embedder, Reranker
from legalrag.lineage import Lineage
from legalrag.retrieve import Retriever
from legalrag.store import Store

TODAY, BUDGET, SLACK = 20261225, 1500, 0.02
FLOOR = {"law_complete": 0.88, "case_precision": 0.75, "past_law_found": 1.0}
NEVER = ("old_law_shown", "future_cases_shown")       # these have no floor: one is too many
LAST = pathlib.Path("results/gate.json")


def token_counter():
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(os.environ["EMBED_DIR"] + "/tokenizer.json")
    tok.no_truncation(); tok.no_padding()
    return lambda text: len(tok.encode(text, add_special_tokens=False).ids)


def measure():
    parents = json.load(open("data/parents.json"))
    truth = json.load(open("data/cases_truth.json"))
    search = Retriever(Store("data/legal.db"), Embedder(), Reranker(),
                       Lineage(json.load(open("data/lineage.json"))))
    count = token_counter()
    law, case, past = [], [], []
    bad = dict.fromkeys(NEVER, 0)
    for g in corpus.golden():
        if g["kind"] == "none":
            continue                                  # the checker, not the search, refuses these
        day = int(g["as_of"].replace("-", "")) if g["as_of"] else TODAY
        edition = corpus.edition_on(g["as_of"] or "2026-12-25")
        need = {f"{edition}:{corpus.number_of(c, edition)}" for c in g["need"]}
        sources, _ = assemble(search(g["q"], day), parents, BUDGET, count)
        laws = {s.ref for s in sources if s.kind == "law"}
        cases = [s for s in sources if s.kind == "case"]
        bad["old_law_shown"] += any(not ref.startswith(f"{edition}:") for ref in laws)
        decided = [int(re.search(r"\d{4}-\d\d-\d\d", s.label)[0].replace("-", "")) for s in cases]
        bad["future_cases_shown"] += any(d > day for d in decided)
        (past if g["as_of"] else law).append(need <= laws)
        family = set().union(*(corpus.ancestors(c) for c in g["need"]))
        right = {c for c, about in truth.items() if family & set(about)}
        if right and cases and not g["as_of"]:
            case.append(len({s.ref for s in cases} & right) / len(cases))
    mean = lambda xs: round(sum(xs) / len(xs), 4)
    return {"law_complete": mean(law), "case_precision": mean(case), "past_law_found": mean(past), **bad}


def verdict(new, old):
    failed = [f"{k} is {new[k]:.2f}, the floor is {v:.2f}" for k, v in FLOOR.items() if new[k] < v]
    failed += [f"{k} fell from {old[k]:.2f} to {new[k]:.2f}"
               for k in FLOOR if k in old and new[k] < old[k] - SLACK]
    return failed + [f"{k} happened {new[k]} times" for k in NEVER if new[k]]


if __name__ == "__main__":
    new = measure()
    print(json.dumps(new, indent=1))
    old = json.loads(LAST.read_text()) if LAST.exists() else {}
    if failed := verdict(new, old):
        raise SystemExit("Release blocked:\n  " + "\n  ".join(failed))
    if "--accept" in sys.argv:
        LAST.write_text(json.dumps(new, indent=1) + "\n")
    print("Release allowed")
