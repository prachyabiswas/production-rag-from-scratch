"""PDF -> clauses -> chunks -> vectors -> Milvus. Run this first.

The index goes into the file data/legal.db, or to the server that MILVUS_URI names."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from legalrag import chunk, corpus, parse
from legalrag.embed import Embedder
from legalrag.store import CASE, LAW, Store

DATA = pathlib.Path("data")
FOREVER = 99991231


def main(n_cases=600):
    DATA.mkdir(exist_ok=True)
    parents, laws = {}, []
    for i, ed in enumerate(corpus.YEARS):
        pdf = DATA / f"manual_{ed}.pdf"
        corpus.write_manual_pdf(ed, pdf)
        clauses, orphans = parse.parse_manual(pdf)
        problems = parse.validate(clauses, orphans)
        if problems:
            raise SystemExit("\n".join(problems))           # never index a broken parse
        start = int(corpus.EFFECTIVE[ed].replace("-", ""))
        end = (int(corpus.EFFECTIVE[corpus.YEARS[i + 1]].replace("-", ""))
               if i + 1 < len(corpus.YEARS) else FOREVER)
        p, kids = chunk.build_law_chunks(clauses, ed, start, end)
        parents |= p; laws += kids
    cases = corpus.make_cases(n_cases)
    rows = chunk.build_case_chunks(cases, corpus.edition_on)
    embed, store = Embedder(), Store()
    store.create("laws", LAW); store.load("laws", laws, embed([r["text"] for r in laws]))
    store.create("cases", CASE); store.load("cases", rows, embed([r["text"] for r in rows]))
    (DATA / "parents.json").write_text(json.dumps(parents, indent=1))
    (DATA / "lineage.json").write_text(json.dumps(corpus.lineage_rows(), indent=0))
    (DATA / "cases_truth.json").write_text(json.dumps({c["case_id"]: c["_concepts"] for c in cases}))
    print(f"{len(laws)} clause chunks in {len(parents)} sections, {len(rows)} cases indexed")


if __name__ == "__main__":
    main(*map(int, sys.argv[1:]))
