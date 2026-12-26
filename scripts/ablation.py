"""The experiments behind the numbers in the chapters. Results go to results/ablation.json.

    python scripts/ablation.py                      # everything, about 20 minutes
    python scripts/ablation.py systems crowding     # only these experiments
"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from legalrag import chunk, corpus, parse
from legalrag.context import assemble
from legalrag.embed import Embedder, Reranker
from legalrag.ids import clause_refs, searchable
from legalrag.lineage import Lineage
from legalrag.metrics import (bootstrap_ci, ndcg_at, paired_gain, recall_at,
                              reciprocal_rank)
from legalrag.retrieve import CASE_OUT, LAW_OUT, Retriever, quoted
from legalrag.store import LAW, Store

TODAY, BUDGET = 20261225, 1500
embed, rerank = Embedder(), Reranker()
store = Store("data/legal.db")
lineage = Lineage(json.load(open("data/lineage.json")))
parents = json.load(open("data/parents.json"))
truth = json.load(open("data/cases_truth.json"))
count = lambda s: len(embed.onnx.tok.encode(s).ids) if embed.onnx else len(embed.st.tokenizer.encode(s))
if embed.onnx:                       # token counting must not be cut at the embedding limit
    from tokenizers import Tokenizer
    import os
    _t = Tokenizer.from_file(os.environ["EMBED_DIR"] + "/tokenizer.json"); _t.no_truncation(); _t.no_padding()
    count = lambda s: len(_t.encode(s, add_special_tokens=False).ids)

gold = corpus.golden()
main = [g for g in gold if g["kind"] in ("plain", "identifier", "multi")]
KEY = {g["qid"]: [f"2026:{corpus.number_of(c, 2026)}" for c in g["need"]] for g in main}
REL = {}
for g in main:
    fam = set().union(*(corpus.ancestors(c) for c in g["need"]))
    REL[g["qid"]] = {cid for cid, cs in truth.items() if fam & set(cs)}
QV = dict(zip([g["qid"] for g in gold], embed([g["q"] for g in gold])))
OUT = {"n_questions": {k: sum(g["kind"] == k for g in gold) for k in
                       ("plain", "identifier", "multi", "historical", "none")}}
mean = lambda xs: float(np.mean(list(xs)))


# ------------------------------------------------------------------ 1. crowding in one shared index
def crowding():
    laws = [f"Clause {c['clause']} {c['title']}. {c['text']}" for c in corpus.clauses(2026)]
    big = corpus.make_cases(4800, seed=11)
    V = np.vstack([embed(laws), embed([c["text"] for c in big])])
    qs = [g for g in main if g["kind"] != "identifier"]
    Q = np.array([QV[g["qid"]] for g in qs])
    rows = []
    for n in (50, 150, 300, 600, 1200, 2400, 4800):
        S = Q @ V[:len(laws) + n].T
        top = np.argsort(-S, axis=1)[:, :5]
        is_law = top < len(laws)
        rows.append({"cases": n, "law_share_top5": float(is_law.mean()),
                     "no_law_at_all": float((is_law.sum(1) == 0).mean()),
                     "no_case_at_all": float((is_law.sum(1) == 5).mean())})
    return rows


# ------------------------------------------------------------------ 2. old editions crowd out the law in force
def version_crowding():
    qs = [g for g in main if g["kind"] == "plain"]
    stale, distinct, ok = [], [], []
    for g in qs:
        rows = store.search("laws", QV[g["qid"]], "", 5, "", "dense", LAW_OUT)
        stale.append(rows[0]["edition"] != 2026)
        distinct.append(len({(r["text"].split("\n", 1)[0].split(" > ")[-1].split(" ", 2)[2]) for r in rows}))
        ok.append(rows[0]["key"] in KEY[g["qid"]])
    filt = [store.search("laws", QV[g["qid"]], "", 5, f"valid_to > {TODAY}", "dense", LAW_OUT)[0]["key"]
            in KEY[g["qid"]] for g in qs]
    return {"top1_superseded": mean(stale), "distinct_rules_in_top5": mean(distinct),
            "right_and_current_top1": mean(ok), "with_date_filter_top1": mean(filt)}


# ------------------------------------------------------------------ 3. finding the clause
def law_search():
    raw = Store("data/raw.db"); raw.create("raw", LAW)
    kids = []
    for ed in (2026,):
        cl, _ = parse.parse_manual(f"data/manual_{ed}.pdf")
        kids += chunk.build_law_chunks(cl, ed, 20260101, 99991231)[1]
    bare = [k | {"text": k["text"].split("\n", 1)[1], "sparse_text": k["text"]} for k in kids]
    raw.load("raw", bare, embed([k["text"] for k in bare]))
    R = Retriever(store, embed, rerank, lineage)
    live = f"valid_to > {TODAY}"

    def ranks(fn, kinds):
        qs = [g for g in main if g["kind"] in kinds]
        return [(fn(g), KEY[g["qid"]]) for g in qs]
    systems = {
        "dense, clause text only": lambda g: raw.search("raw", QV[g["qid"]], "", 10, "", "dense", LAW_OUT),
        "dense, with breadcrumb": lambda g: store.search("laws", QV[g["qid"]], "", 10, live, "dense", LAW_OUT),
        "keyword (BM25), plain words": lambda g: raw.search("raw", QV[g["qid"]], g["q"], 10, "", "sparse", LAW_OUT),
        "keyword (BM25), identifier tokens": lambda g: store.search("laws", QV[g["qid"]], searchable(g["q"]), 10,
                                                                    live, "sparse", LAW_OUT),
        "hybrid (RRF)": lambda g: store.search("laws", QV[g["qid"]], searchable(g["q"]), 10, live, "hybrid", LAW_OUT),
        "hybrid + reranker": lambda g: R._best(g["q"], store.search("laws", QV[g["qid"]], searchable(g["q"]), 12,
                                                                   live, "hybrid", LAW_OUT), 10),
        "full: lookup, hybrid, reranker": lambda g: R.find_laws(g["q"], TODAY, 10)}
    out = {}
    for name, fn in systems.items():
        out[name] = {}
        for kind in ("plain", "identifier"):
            rs = [([r["key"] for r in rows], need) for rows, need in ranks(fn, (kind,))]
            hit1 = [float(k[0] in need) if k else 0.0 for k, need in rs]
            out[name][kind] = {"hit1": mean(hit1), "hit3": mean(recall_at(k, n, 3) for k, n in rs),
                               "mrr": mean(reciprocal_rank(k, n) for k, n in rs),
                               "hit1_ci": bootstrap_ci(hit1)[1:]}
    return out


# ------------------------------------------------------------------ 4. finding the cases that apply the clause
def case_search():
    R = Retriever(store, embed, rerank, lineage)
    qs = [g for g in main if g["kind"] == "plain" and REL[g["qid"]]]
    usable = f"decided <= {TODAY}"
    rows = {k: {"p5": [], "ndcg5": [], "found": [], "wrong_rule": []} for k in
            ("topic search, dense", "topic search, hybrid", "current number only",
             "all numbers, year ignored", "versioned lineage keys")}
    for g in qs:
        rel = REL[g["qid"]]
        top = R.find_laws(g["q"], TODAY, 1)[0]
        vec = embed.query(f"{g['q']}\n{top['text']}")
        num = top["clause"]
        hist = lineage.history(top["key"])
        years = [y for y in corpus.YEARS]
        any_year = {f"{y}:{k.split(':')[1]}" for k in hist for y in years}
        runs = {
            "topic search, dense": store.search("cases", vec, "", 5, usable, "dense", CASE_OUT),
            "topic search, hybrid": store.search("cases", vec, searchable(g["q"]), 5, usable, "hybrid", CASE_OUT),
            "current number only": store.exact("cases", vec, usable + " and array_contains_any(refs, " +
                                               quoted({f"{y}:{num}" for y in years}) + ")", 5, CASE_OUT),
            "all numbers, year ignored": store.exact("cases", vec, usable + " and array_contains_any(refs, " +
                                                     quoted(any_year) + ")", 5, CASE_OUT),
            "versioned lineage keys": store.exact("cases", vec, usable + " and array_contains_any(refs, " +
                                                  quoted(hist) + ")", 5, CASE_OUT)}
        for name, hits in runs.items():
            ids = [h["id"] for h in hits]
            cap = min(5, len(rel))
            rows[name]["p5"].append(len(set(ids) & rel) / max(1, len(ids)))
            rows[name]["found"].append(len(set(ids) & rel) / cap)
            rows[name]["ndcg5"].append(ndcg_at(ids, rel, 5))
            rows[name]["wrong_rule"].append(len(set(ids) - rel))
    out = {n: {"precision": mean(r["p5"]), "ndcg5": mean(r["ndcg5"]), "found": mean(r["found"]),
               "ndcg5_ci": bootstrap_ci(r["ndcg5"])[1:]} for n, r in rows.items()}
    a = rows["versioned lineage keys"]["ndcg5"]
    out["gain_over_topic_hybrid"] = paired_gain(a, rows["topic search, hybrid"]["ndcg5"])
    out["gain_over_current_number"] = paired_gain(a, rows["current number only"]["ndcg5"])
    out["gain_over_year_ignored"] = paired_gain(a, rows["all numbers, year ignored"]["ndcg5"])
    # only the clauses whose number has changed: this is where lineage earns its keep
    moved = [i for i, g in enumerate(qs) if len({k.split(":")[1] for k in lineage.history(KEY[g["qid"]][0])}) > 1]
    out["moved"] = {"n": len(moved)} | {n: mean(rows[n]["ndcg5"][i] for i in moved) for n in rows}
    out["n"] = len(qs)
    return out


def filtered_hnsw():
    """How often does an approximate index lose rows behind a narrow filter?"""
    look = [c for c in corpus.clauses(2026)]
    V = embed([f"What does clause {c['clause']} of the Manual say?" for c in look])
    empty = sum(not store.search("laws", v, "", 3, f'valid_to > {TODAY} and clause in ["{c["clause"]}"]', "dense",
                                 LAW_OUT) for v, c in zip(V, look))
    want = got = 0
    for g in [g for g in main if g["kind"] == "plain"]:
        where = f"array_contains_any(refs, {quoted(lineage.history(KEY[g['qid']][0]))})"
        a = {r["id"] for r in store.exact("cases", QV[g["qid"]], where, 5, CASE_OUT)}
        b = {r["id"] for r in store.search("cases", QV[g["qid"]], "", 5, where, "dense", CASE_OUT)}
        want += len(a); got += len(a & b)
    return {"lookups": len(look), "lookups_empty": empty, "case_recall_vs_exact": got / want}


# ------------------------------------------------------------------ 5. the whole context, step by step
def systems():
    R = Retriever(store, embed, rerank, lineage)
    cl, _ = parse.parse_manual("data/manual_2026.pdf")
    full = " ".join(f"Clause {c.number} {c.title} {c.text}" for c in cl)
    text_in_force = {f"2026:{c.number}": c.text for c in cl}
    case_rows = {c["id"]: c for c in store.db.query("cases", filter="decided > 0",
                                                    output_fields=["id", "text", "refs"], limit=5000)}
    ids = sorted(case_rows)
    CV = embed([case_rows[i]["text"] for i in ids])
    windows = chunk.fixed_chunks(full, 100, 20)
    clause_txt = [f"Clause {c.number} {c.title}\n{c.text}" for c in cl]
    pools = {"fixed": (windows, embed(windows)), "clause": (clause_txt, embed(clause_txt))}

    def shared(kind, g, k=8):
        texts, V = pools[kind]
        s = np.concatenate([V, CV]) @ QV[g["qid"]]
        top = np.argsort(-s)[:k]
        law = [texts[i] for i in top if i < len(texts)]
        return law, [ids[i - len(texts)] for i in top if i >= len(texts)]

    def two(g, laws="dense", expand=False, link=None):
        if laws == "dense":
            L = store.search("laws", QV[g["qid"]], "", 3, f"valid_to > {TODAY}", "dense", LAW_OUT)
        else:
            L = R.find_laws(g["q"], TODAY, 3)
        if link == "lineage":
            linked, related = R.find_cases(g["q"], L, TODAY, 5)
        else:
            vec = embed([f"{g['q']}\n{L[0]['text']}"])[0] if link else QV[g["qid"]]
            where = f"decided <= {TODAY}"
            linked = []
            if link == "current":
                same = quoted({f"{y}:{L[0]['clause']}" for y in corpus.YEARS})
                linked = store.exact("cases", vec, f"{where} and array_contains_any(refs, {same})", 5, CASE_OUT)
            more = store.search("cases", vec, searchable(g["q"]) if link else "", 5 + len(linked), where,
                                "hybrid" if link else "dense", CASE_OUT)
            have = {c["id"] for c in linked}
            related = [c for c in more if c["id"] not in have][:5 - len(linked)]
        cases = [c["id"] for c in linked + related]
        law = [c["text"] for c in L]
        if expand:
            sec = parents[L[0]["parent_id"]]
            law += [f"Clause {c['number']} {c['title']}\n{c['text']}" for c in sec["clauses"]]
            law += [c["text"] for c in R.follow_refs(L)]
        return law, cases
    variants = [
        ("1  Tutorial RAG: one index, 100-word windows, top 8", lambda g: shared("fixed", g)),
        ("2  + one chunk per clause", lambda g: shared("clause", g)),
        ("3  + two collections, 3 laws and 5 cases", lambda g: two(g)),
        ("4  + clause lookup, hybrid search, reranker", lambda g: two(g, "full")),
        ("5  + parent section and cross-references", lambda g: two(g, "full", True)),
        ("6  + cases linked by today's clause number", lambda g: two(g, "full", True, "current")),
        ("7  + clause lineage (the full design)", lambda g: two(g, "full", True, "lineage"))]
    out, series = [], {}
    for name, fn in variants:
        complete, toks, by_kind = [], [], {"plain": [], "identifier": [], "multi": []}
        cprec = []
        for g in main:
            law, cases = fn(g)
            blob = " ".join(" ".join(law).split())
            done = float(all(text_in_force[k] in blob for k in KEY[g["qid"]]))
            complete.append(done); by_kind[g["kind"]].append(done)
            seen, uniq = set(), []
            for t in law:
                body = t.split("\n", 1)[-1]
                if body not in seen:
                    seen.add(body); uniq.append(t.split(" > ")[-1])
            toks.append(sum(count(t) for t in uniq) + sum(count(case_rows[c]["text"]) for c in cases))
            if REL[g["qid"]]:
                p = len(set(cases) & REL[g["qid"]]) / len(cases) if cases else 0.0
                cprec.append(p)
        series[name] = (complete, cprec)
        out.append({"system": name, "law_complete": mean(complete), "law_ci": bootstrap_ci(complete)[1:],
                    "case_precision": mean(cprec), "case_ci": bootstrap_ci(cprec)[1:], "tokens": mean(toks),
                    **{f"law_{k}": mean(v) for k, v in by_kind.items()}})
    first, last = series[variants[0][0]], series[variants[-1][0]]
    return {"rows": out, "n": len(main), "n_case": len(first[1]),
            "gain_law": paired_gain(last[0], first[0]), "gain_case": paired_gain(last[1], first[1])}


# ------------------------------------------------------------------ 6. knowing when to stay silent
def abstention():
    R = Retriever(store, embed, rerank, lineage)
    score = {}
    for g in gold:
        if g["kind"] in ("plain", "multi", "none"):
            pool = store.search("laws", QV[g["qid"]], searchable(g["q"]), 12, f"valid_to > {TODAY}", "hybrid", LAW_OUT)
            score[g["qid"]] = R._best(g["q"], pool, 1)[0]["rerank"]
    yes = np.array([score[g["qid"]] for g in gold if g["kind"] in ("plain", "multi")])
    no = np.array([score[g["qid"]] for g in gold if g["kind"] == "none"])
    auc = float(np.mean([(a > b) + .5 * (a == b) for a in yes for b in no]))
    table = [{"threshold": float(t), "answered_when_it_should": float((yes >= t).mean()),
              "refused_when_it_should": float((no < t).mean())} for t in (-9, -7, -5, -3, -1, 1)]
    return {"auc": auc, "n_yes": len(yes), "n_no": len(no), "table": table,
            "median_yes": float(np.median(yes)), "median_no": float(np.median(no)),
            "yes": yes.round(2).tolist(), "no": no.round(2).tolist()}


# ------------------------------------------------------------------ 7. questions about the past
def historical():
    R = Retriever(store, embed, rerank, lineage)
    qs, now, then = [g for g in gold if g["kind"] == "historical"], [], []
    for g in qs:
        day = int(g["as_of"].replace("-", ""))
        ed = corpus.edition_on(g["as_of"])
        want = f"{ed}:{corpus.number_of(g['need'][0], ed)}"
        a, b = R.find_laws(g["q"], TODAY, 3), R.find_laws(g["q"], day, 3)
        fact = lambda rows: any(g["must"].lower() in " ".join(r["text"].lower().split()) for r in rows)
        now.append((any(r["key"] == want for r in a), fact(a))); then.append((any(r["key"] == want for r in b), fact(b)))
    return {"n": len(qs), "today_filter_fact": mean(x[1] for x in now), "as_of_filter_fact": mean(x[1] for x in then),
            "as_of_right_version": mean(x[0] for x in then)}


# ------------------------------------------------------------------ 8. no mapping table? propose one
def propose_lineage():
    from difflib import SequenceMatcher
    rows, auto, right_auto, detail = corpus.lineage_rows(), 0, 0, []
    total = right = 0
    for old, new in zip(corpus.YEARS, corpus.YEARS[1:]):
        A, B = list(corpus.clauses(old)), list(corpus.clauses(new))
        S = embed([a["title"] + ". " + a["text"] for a in A]) @ embed([b["title"] + ". " + b["text"] for b in B]).T
        want = {}
        for o, s, n, d, kind in rows:
            if (o, n) == (old, new) and s:
                want.setdefault(s, set()).add(d)
        for i, a in enumerate(A):
            j = int(np.argmax(S[i])); b = B[j]
            same = SequenceMatcher(None, a["text"], b["text"]).ratio()
            sure = S[i, j] > .9 and same > .9
            guess = b["clause"] if S[i, j] > .75 else None
            good = guess in want[a["clause"]]
            total += 1; right += good; auto += sure; right_auto += sure and good
            if not sure:
                detail.append((f"{old}:{a['clause']}", f"{new}:{guess}" if guess else "gone?", round(float(S[i, j]), 2),
                               round(same, 2), bool(good)))
    return {"pairs": total, "accuracy": right / total, "auto_share": auto / total,
            "auto_accuracy": right_auto / auto, "for_human": detail}


# ------------------------------------------------------------------ 9. the parent forgives a near miss
def rescue():
    R = Retriever(store, embed, rerank, lineage)
    qs = [g for g in main if g["kind"] == "plain"]
    top = [R.find_laws(g["q"], TODAY, 1)[0]["key"] for g in qs]
    clause = [k in KEY[g["qid"]] for k, g in zip(top, qs)]
    section = [k.split(".")[0] == KEY[g["qid"]][0].split(".")[0] for k, g in zip(top, qs)]
    examples = [(g["q"], k, KEY[g["qid"]][0]) for g, k, c, s_ in zip(qs, top, clause, section) if s_ and not c]
    return {"n": len(qs), "right_clause": mean(clause), "right_section": mean(section), "examples": examples[:8]}


# ------------------------------------------------------------------ 10. which embedding model? choose on dev, report on test
def bakeoff():
    import onnxruntime as ort
    from tokenizers import Tokenizer
    kids = [r["text"] for r in store.db.query("laws", filter="edition == 2026", output_fields=["text", "key"], limit=100)]
    keys = [r["key"] for r in store.db.query("laws", filter="edition == 2026", output_fields=["text", "key"], limit=100)]
    plain = [g for g in main if g["kind"] == "plain"]
    dev, test = plain[0::2], plain[1::2]               # first and second question of every clause

    def onnx(path, pool, prefix):
        net, tok = ort.InferenceSession(f"{path}/model.onnx", providers=["CPUExecutionProvider"]), Tokenizer.from_file(f"{path}/tokenizer.json")
        tok.enable_padding(); tok.enable_truncation(512)

        def run(texts, query=False):
            out = []
            for i in range(0, len(texts), 16):
                e = tok.encode_batch([(prefix if query else "") + t for t in texts[i:i + 16]])
                f = {"input_ids": np.array([x.ids for x in e]), "attention_mask": np.array([x.attention_mask for x in e]),
                     "token_type_ids": np.array([x.type_ids for x in e])}
                h = net.run(None, {k: v.astype(np.int64) for k, v in f.items()})[0]
                m = f["attention_mask"]
                v = h[:, 0] if pool == "cls" else (h * m[..., None]).sum(1) / m.sum(1, keepdims=True)
                out.append(v / np.linalg.norm(v, axis=1, keepdims=True))
            return np.vstack(out)
        return run
    root = pathlib.Path(__import__("os").environ["EMBED_DIR"]).parent
    models = {"all-MiniLM-L6-v2": onnx(root / "minilm", "mean", ""),
              "bge-small-en-v1.5 (int8)": onnx(root / "bge", "cls", "Represent this sentence for searching relevant passages: ")}
    out = {}
    for name, m in models.items():
        D = m(kids)
        for tag, qs in (("dev", dev), ("test", test)):
            S = m([g["q"] for g in qs], True) @ D.T
            order = np.argsort(-S, axis=1)
            ranked = [[keys[j] for j in row] for row in order]
            need = [KEY[g["qid"]] for g in qs]
            rr = []
            for g, row in zip(qs, order):
                pool = [int(j) for j in row[:12]]
                sc = rerank.scores(g["q"], [kids[j] for j in pool])
                rr.append([keys[pool[i]] for i in np.argsort(-sc)])
            out.setdefault(name, {})[tag] = {
                "hit1": mean(r[0] in n for r, n in zip(ranked, need)), "hit3": mean(recall_at(r, n, 3) for r, n in zip(ranked, need)),
                "mrr": mean(reciprocal_rank(r, n) for r, n in zip(ranked, need)),
                "hit1_rerank": mean(r[0] in n for r, n in zip(rr, need)), "hit3_rerank": mean(recall_at(r, n, 3) for r, n in zip(rr, need))}
    return out | {"n_dev": len(dev), "n_test": len(test)}


# ------------------------------------------------------------------ 11. does the citation checker catch lies?
def verifier():
    import re
    from legalrag.answer import Answer, Claim
    from legalrag.verify import check
    R = Retriever(store, embed, rerank, lineage)
    hits, total, alarms, clean = {}, {}, 0, 0
    for g in [g for g in main if g["kind"] != "identifier"]:
        ev = R(g["q"], TODAY)
        src, _ = assemble(ev, parents, BUDGET, count)
        by_ref = {s.ref: s for s in src}
        want = [by_ref[k] for k in KEY[g["qid"]] if k in by_ref]
        if not want:
            continue
        s = want[0]
        sentences = [x.rstrip(".") for x in re.split(r"(?<=\.)\s+", s.text) if 4 <= len(x.split()) <= 40]
        if not sentences:
            continue
        quote = next((x for x in sentences if re.search(r"\d", x)), sentences[0])
        make = lambda text=quote, sid=s.sid, q=quote: Answer(answerable=True, claims=[Claim(text=text, sources=[sid], quote=q)])
        clean += 1; alarms += bool(check(make(), src, lineage)[0])
        lies = {"invented source id": make(sid="S99")}
        other = next((x for x in src if x.kind == "law" and x.ref != s.ref), None)
        if other:
            lies["right words, wrong source"] = make(sid=other.sid)
        ws = quote.split(); k = len(ws) // 2
        lies["quote changed by one word"] = make(q=" ".join(ws[:k] + ["reportedly"] + ws[k + 1:]))
        digits = re.search(r"\d+", quote)
        if digits:
            lies["number changed in the claim"] = make(text=quote.replace(digits[0], str(int(digits[0]) + 7), 1))
        flipped = re.sub(r"\b(may|must|can|is|are|does|costs|keeps|ends|needs)\b", r"\1 not", quote, count=1)
        if flipped != quote:
            lies["meaning reversed (a 'not' added)"] = make(text=flipped)
        for name, a in lies.items():
            total[name] = total.get(name, 0) + 1
            hits[name] = hits.get(name, 0) + bool(check(a, src, lineage)[0])
    return {"clean_answers": clean, "false_alarms": alarms,
            "caught": {n: {"n": total[n], "caught": hits[n]} for n in total}}


# ------------------------------------------------------------------ 12. which clause numbers should open the cases?
def link_scope():
    """The winning clause only, or every clause of its section and every clause that it refers to?"""
    R = Retriever(store, embed, rerank, lineage)
    qs = [g for g in main if g["kind"] == "plain" and REL[g["qid"]]]
    rows = {k: {"p": [], "n": []} for k in ("winner only", "winner and its references", "whole section and references")}
    for g in qs:
        L = R.find_laws(g["q"], TODAY, 3); top = L[0]
        vec = embed.query(f"{g['q']}\n{top['text']}")
        refs = [f"2026:{n}" for n in top["refs"]]
        sec = [f"2026:{c['number']}" for c in parents[top["parent_id"]]["clauses"]]
        more = [f"2026:{n}" for c in parents[top["parent_id"]]["clauses"] for n in clause_refs(c["text"])]
        for name, base in (("winner only", [top["key"]]), ("winner and its references", [top["key"], *refs]),
                           ("whole section and references", [*sec, *more])):
            keys = set().union(*(lineage.history(k) for k in base))
            hits = store.exact("cases", vec, f"decided <= {TODAY} and array_contains_any(refs, {quoted(keys)})", 5, CASE_OUT)
            ids = [h["id"] for h in hits]
            rows[name]["p"].append(len(set(ids) & REL[g["qid"]]) / max(1, len(ids))); rows[name]["n"].append(len(keys))
    return {n: {"precision": mean(r["p"]), "keys": mean(r["n"])} for n, r in rows.items()}


# ------------------------------------------------------------------ 13. swap in the better embedding model
def upgrade():
    import os
    bge = Embedder(str(pathlib.Path(os.environ["EMBED_DIR"]).parent / "bge"), "cls",
                   "Represent this sentence for searching relevant passages: ")
    other = Store("data/bge.db")
    from legalrag.store import CASE
    laws = store.db.query("laws", filter="edition >= 0", output_fields=["id", "text", "sparse_text", "edition", "refs", "parent_id",
                                                                      "clause", "key", "valid_from", "valid_to"], limit=5000)
    cases = store.db.query("cases", filter="decided > 0", output_fields=["id", "text", "sparse_text", "edition", "refs", "name", "decided",
                                                                       "outcome", "treatment"], limit=5000)
    laws = [r | {"refs": list(r["refs"])} for r in laws]; cases = [r | {"refs": list(r["refs"])} for r in cases]
    other.create("laws", LAW); other.load("laws", laws, bge([r["text"] for r in laws]))
    other.create("cases", CASE); other.load("cases", cases, bge([r["text"] for r in cases]))
    second = {g["qid"] for i, g in enumerate([g for g in main if g["kind"] == "plain"]) if i % 2}
    designs = {"MiniLM, hybrid, reranker": Retriever(store, embed, rerank, lineage),
               "bge-small, dense only": Retriever(other, bge, None, lineage, "dense"),
               "bge-small, hybrid, reranker": Retriever(other, bge, rerank, lineage)}
    out = {}
    for name, R in designs.items():
        law, case, tl, tc = [], [], [], []
        for g in main:
            ev = R(g["q"], TODAY)
            src, _ = assemble(ev, parents, BUDGET, count)
            have = {s.ref for s in src if s.kind == "law"}
            ok = float(all(k in have for k in KEY[g["qid"]])); law.append(ok)
            shown = [c["id"] for c in ev.linked + ev.related]
            p = len(set(shown) & REL[g["qid"]]) / len(shown) if REL[g["qid"]] else None
            if p is not None: case.append(p)
            if g["qid"] in second:
                tl.append(ok); tc += [p] if p is not None else []
        out[name] = {"law_complete": mean(law), "law_ci": bootstrap_ci(law)[1:], "case_precision": mean(case), "case_ci": bootstrap_ci(case)[1:],
                     "law_test": mean(tl), "case_test": mean(tc), "n_test": len(tl)}
        out.setdefault("_law", {})[name] = law; out.setdefault("_case", {})[name] = case
    a, b = "bge-small, dense only", "MiniLM, hybrid, reranker"
    out["gain_law"] = paired_gain(out["_law"][a], out["_law"][b]); out["gain_case"] = paired_gain(out["_case"][a], out["_case"][b])
    del out["_law"], out["_case"]
    return out


# ------------------------------------------------------------------ 15. does a planner help?
def planner():
    """Questions that need several clauses: one search, a deeper search, a planner, the parent."""
    from legalrag.plan import research
    R = Retriever(store, embed, rerank, lineage)
    qs = [g for g in main if g["kind"] == "multi"]

    def section(laws):
        sec = parents[laws[0]["parent_id"]]
        return ({f"2026:{c['number']}" for c in sec["clauses"]} | {c["key"] for c in laws}
                | {c["key"] for c in R.follow_refs(laws)})

    def by_plan(g, k):
        found, asked = research(g["q"], lambda q: R.find_laws(q, TODAY, k))
        return {c["key"] for c in found}, len(asked)
    ways = {
        "one search, 3 clauses": lambda g: ({c["key"] for c in R.find_laws(g["q"], TODAY, 3)}, 1),
        "planner, 2 clauses per search": lambda g: by_plan(g, 2),
        "planner, 3 clauses per search": lambda g: by_plan(g, 3),
        "one search, 5 clauses": lambda g: ({c["key"] for c in R.find_laws(g["q"], TODAY, 5)}, 1),
        "one search, parent section and references": lambda g: (section(R.find_laws(g["q"], TODAY, 3)), 1)}
    out = {"n": len(qs)}
    for name, fn in ways.items():
        got = [fn(g) for g in qs]
        out[name] = {"complete": mean(set(KEY[g["qid"]]) <= keys for g, (keys, _) in zip(qs, got)),
                     "clauses": mean(len(keys) for keys, _ in got), "searches": mean(n for _, n in got)}
    return out


if __name__ == "__main__":
    want = sys.argv[1:]
    path = pathlib.Path("results/ablation.json")
    if path.exists():
        OUT = json.loads(path.read_text()) | OUT
    for fn in (crowding, version_crowding, law_search, case_search, filtered_hnsw, systems, abstention, historical, propose_lineage,
               rescue, bakeoff, verifier, link_scope, upgrade, planner):
        if not want or fn.__name__ in want:
            OUT[fn.__name__] = fn()
            print("==", fn.__name__); print(json.dumps(OUT[fn.__name__], indent=1)[:3800])
            path.write_text(json.dumps(OUT, indent=1))
