"""Short demonstrations for single chapters. Results go to results/small.json."""
import json
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from legalrag import corpus
from legalrag.embed import Embedder, Reranker
from legalrag.lineage import Lineage
from legalrag.quality import readable_share
from legalrag.retrieve import Retriever
from legalrag.store import Store
from legalrag.context import assemble

embed, rerank = Embedder(), Reranker()
out = {}

PAIRS = [("same meaning, other words", "Can my wife take a job?", "A dependent spouse may apply for a work card."),
         ("opposite meaning", "The spouse may work while the renewal is pending.", "The spouse may not work while the renewal is pending."),
         ("another clause number", "What does clause 5.3 say?", "What does clause 3.5 say?"),
         ("another year", "The rule in force on 1 March 2021", "The rule in force on 1 March 2026"),
         ("another amount", "Form N-210 costs 410 marks.", "Form N-210 costs 520 marks."),
         ("no relation", "Can my wife take a job?", "Translations need a certificate.")]
a, b = embed([p[1] for p in PAIRS]), embed([p[2] for p in PAIRS])
out["pairs"] = [{"kind": k, "a": x, "b": y, "cos": float(u @ v)} for (k, x, y), u, v in zip(PAIRS, a, b)]

cl = [c["text"] for c in corpus.clauses(2026)]
out["readable_manual_min"] = min(readable_share(t) for t in cl)

from legalrag import chunk
whole = " ".join(f"Clause {c['clause']} {c['title']} {c['text']}" for c in corpus.clauses(2026))
out["windows"] = {f"{size}/{ov}": sum(any(t in w for w in chunk.fixed_chunks(whole, size, ov)) for t in cl)
                  for size, ov in ((50, 10), (100, 20), (150, 30), (200, 40))}

lineage = Lineage(json.load(open("data/lineage.json")))
parents = json.load(open("data/parents.json"))
R = Retriever(Store("data/legal.db"), embed, rerank, lineage)
qs = [g["q"] for g in corpus.golden() if g["kind"] == "plain"][:40]
R(qs[0], 20261225)
def med(fn, items):
    t = []
    for x in items:
        s = time.perf_counter(); fn(x); t.append((time.perf_counter() - s) * 1e3)
    return {"p50": float(np.median(t)), "p95": float(np.percentile(t, 95))}
pool = R.store.search("laws", embed([qs[0]])[0], qs[0], 12, "valid_to > 20261225", "hybrid")
laws = {q: R.find_laws(q, 20261225) for q in qs}
evs = [R(q, 20261225) for q in qs]
wc = lambda s: len(s.split())
out["ms"] = {"embed": med(lambda q: embed([q]), qs), "hybrid": med(lambda q: R.store.search("laws", embed.onnx and np.ones(384, np.float32) / 384 ** .5, q, 12, "valid_to > 20261225", "hybrid"), qs),
             "rerank12": med(lambda q: rerank.scores(q, [p["text"] for p in pool]), qs), "find_laws": med(lambda q: R.find_laws(q, 20261225), qs),
             "find_cases": med(lambda q: R.find_cases(q, laws[q], 20261225), qs), "assemble": med(lambda e: assemble(e, parents, 1500, wc), evs)}

# do privacy placeholders disturb the search?
from legalrag.guard import Vault
plain = [g for g in corpus.golden() if g["kind"] == "plain"]
key = lambda g: f"2026:{corpus.number_of(g['need'][0], 2026)}"
hits = lambda f: sum(R.find_laws(f(g["q"]), 20261225, 1)[0]["key"] == key(g) for g in plain)
pre = "Client [PERSON_1], receipt [RECEIPT_1]: "
out["placeholders"] = {"n": len(plain), "clean": hits(lambda q: q), "with": hits(lambda q: pre + q),
                       "removed": hits(lambda q: Vault.for_search(pre + q))}

# follow-up questions: first question, follow-up, the same written so that it stands alone, clause
FOLLOW = [
    ("Can the spouse of a skilled worker get permission to work?", "And how much does it cost?",
     "How much does the work card for a dependent spouse cost?", "7.1"),
    ("How does a dependent spouse apply for the work card?", "How early can I renew it?",
     "How early can a dependent spouse renew the work card?", "1.5"),
    ("Who can get the spouse work card?", "What about our children?",
     "Can dependent children get the work card?", "1.1"),
    ("May a spouse with the work card be self-employed?", "What if my husband loses his status?",
     "What happens to the spouse's work card if the skilled worker loses status?", "1.4"),
    ("Can I change from visitor to student without leaving?", "When may the classes start?",
     "When may a person changing from visitor to student status start classes?", "2.3"),
    ("What does a future student need to show?", "And can I work next to it?",
     "How much may a student work during the studies?", "2.4"),
    ("How long can a skilled worker stay in total?", "Do my trips home count?",
     "Do days abroad count toward the six-year limit of a skilled worker?", "3.2"),
    ("Can a skilled worker stay longer than six years?", "Which papers does my employer need for that?",
     "Which evidence must the employer file for an extension beyond six years?", "3.5"),
    ("My employer wants to end my job early. What must the company do?", "And how long may I stay then?",
     "How long may a skilled worker stay after the job ends?", "5.6"),
    ("When may I start with a new employer?", "What happens if they say no?",
     "What happens if the petition of the new employer is denied?", "5.4"),
    ("What is my priority date?", "Do I lose it if I change jobs?",
     "Do I keep my priority date when I change employer?", "6.2"),
    ("I cannot pay the fee for the work card. Is there help?", "Does that also work for my employer's petition?",
     "Is a fee waiver available for an employer's petition?", "7.2"),
    ("How do I appeal a refusal?", "What if I have new evidence instead?",
     "Can I ask to reopen a case with new evidence after a refusal?", "10.5"),
    ("I overstayed by seven months. When can I come back?", "And if it had been more than a year?",
     "How long is the re-entry bar after an overstay of more than one year?", "8.1"),
    ("I fell out of student status. Can I get it back?", "How long do I have for that?",
     "What is the deadline to ask for reinstatement of student status?", "8.3"),
    ("My request to change status is pending. May I travel?", "Is it the same for an extension?",
     "Does travel affect a pending request to extend the same status?", "9.2")]
found = lambda q, no: no in [c["clause"] for c in R.find_laws(q, 20261225, 3)]
out["follow"] = {"n": len(FOLLOW), "alone": sum(found(f, no) for _, f, _, no in FOLLOW),
                 "with_previous": sum(found(f"{a} {f}", no) for a, f, _, no in FOLLOW),
                 "rewritten": sum(found(s, no) for _, _, s, no in FOLLOW)}

# the default tokenizer cannot tell clause 5.3 from clause 3.5
import tempfile
from legalrag.store import LAW
T = Store(tempfile.mkdtemp() + "/t.db", dim=4)
T.create("t", LAW)
docs = ["clause 5.3 text about jobs", "clause 3.5 text about jobs", "clause 5 has 3 parts about jobs"]
T.load("t", [{"id": str(i), "text": d, "sparse_text": d, "edition": 1, "refs": [], "parent_id": "p", "clause": "1.1",
              "key": "k", "valid_from": 1, "valid_to": 9} for i, d in enumerate(docs)], np.eye(4, dtype=np.float32)[:3])
out["tokenizer"] = [[h["text"], round(h["score"], 4)] for h in T.search("t", np.ones(4, np.float32), "5.3", 3, mode="sparse")]

# one question packed with four budgets
from tokenizers import Tokenizer
import os
_t = Tokenizer.from_file(os.environ["EMBED_DIR"] + "/tokenizer.json"); _t.no_truncation(); _t.no_padding()
count = lambda x: len(_t.encode(x, add_special_tokens=False).ids)
ev = R("How does a dependent spouse apply for the work card and how much does it cost?", 20261225)
out["trace"] = {}
for b in (300, 500, 800, 1500):
    kept, used = assemble(ev, parents, b, count)
    out["trace"][str(b)] = [used, [k.ref.split(":")[1] for k in kept if k.kind == "law"], sum(k.kind == "case" for k in kept)]

# one audit record
from legalrag.answer import QuoteOnly
from legalrag.guard import Cascade, OnnxClassifier
from legalrag.pipeline import Pipeline
P = Pipeline(R, parents, QuoteOnly(), count, guard=Cascade(OnnxClassifier()), versions={"prompt": "3", "model": "quote-only", "index": "v7"})
P.ask("warm up: what does clause 5.3 say?", 20261225)
res = P.ask("Receipt EAC2190012345: do I need to wait for the transfer approval before my first day at the new firm?", 20261225)
out["audit"], out["audit_answer"] = res.audit, res.claims

# the same question, step by step
raw = "Receipt EAC2190012345: do I need to wait for the transfer approval before my first day at the new firm?"
ev = R(Vault.for_search(Vault().hide(raw)), 20261225)
keys = lineage.history(ev.laws[0]["key"])
name = lambda c: c["text"].split("\n")[0].split(" > ")[-1]
out["walk"] = {"question": raw, "safe": res.audit["question"],
               "ranked": [[name(c), round(c["rerank"], 1)] for c in ev.laws],
               "section": parents[ev.laws[0]["parent_id"]]["title"],
               "n_clauses": len(parents[ev.laws[0]["parent_id"]]["clauses"]),
               "history": sorted(keys, reverse=True),
               "cases": [[c["id"], c["decided"], sorted(set(c["refs"]) & keys)] for c in ev.linked],
               "sources": len(res.sources), "tokens": res.audit["tokens"], "answer": res.claims[0]}
pathlib.Path("results/small.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
