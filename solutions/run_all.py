"""Run and grade the coding solutions. Output goes to results/solutions.json."""
import json
import pathlib
import re
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c1_polarity import PARAPHRASES, polarity_differs
from c2_weights import weighted_rrf
from c3_two_rules import split_places
from c5_as_of import as_of
from c6_ocr_headings import parse_scan

from legalrag import corpus
from legalrag.embed import Embedder, Reranker
from legalrag.ids import searchable
from legalrag.lineage import Lineage
from legalrag.metrics import paired_gain, recall_at
from legalrag.retrieve import LAW_OUT, Retriever
from legalrag.store import Store

TODAY = 20261225
out = {}
gold = corpus.golden()

# C1
flips = total = 0
for c in corpus.clauses(2026):
    for sent in re.split(r"(?<=\.)\s+", c["text"]):
        flipped = re.sub(r"\b(may|must|can|is|are)\b", r"\1 not", sent, count=1)
        if flipped != sent and not re.search(r"\bnot not\b", flipped):
            total += 1; flips += polarity_differs(flipped, sent)
out["c1"] = {"flipped": total, "caught": flips, "paraphrases": len(PARAPHRASES),
             "false_alarms": sum(polarity_differs(a, b) for a, b in PARAPHRASES),
             "which": [a for a, b in PARAPHRASES if polarity_differs(a, b)]}

embed, store = Embedder(), Store("data/legal.db")
lineage = Lineage(json.load(open("data/lineage.json")))
R = Retriever(store, embed, Reranker(), lineage)
truth = json.load(open("data/cases_truth.json"))

# C2
plain = [g for g in gold if g["kind"] == "plain"]
key = lambda g: [f"2026:{corpus.number_of(c, 2026)}" for c in g["need"]]
live = f"valid_to > {TODAY}"
lists = []
for g in plain:
    v = embed.query(g["q"])
    lists.append([[r["key"] for r in store.search("laws", v, searchable(g["q"]), 20, live, m, LAW_OUT)] for m in ("dense", "sparse")])
grid, dev, test = [round(x, 1) for x in np.arange(0, 1.01, .1)], range(0, len(plain), 2), range(1, len(plain), 2)
hit = lambda idx, w: float(np.mean([recall_at(weighted_rrf(lists[i], (w, 1 - w)), key(plain[i]), 3) for i in idx]))
curve = {w: hit(dev, w) for w in grid}
best = max(grid, key=lambda w: (curve[w], w))
out["c2"] = {"dev": curve, "best": best, "test_best": hit(test, best), "test_equal": hit(test, .5), "test_dense": hit(test, 1.0)}

# C3
usual, split = [], []
for g in plain:
    fam = set().union(*(corpus.ancestors(c) for c in g["need"]))
    rel = {i for i, cs in truth.items() if fam & set(cs)}
    L = R.find_laws(g["q"], TODAY, 3)
    a = [c["id"] for c in sum(R.find_cases(g["q"], L, TODAY, 5), [])]
    b = [c["id"] for c in split_places(R, g["q"], L, TODAY)]
    usual.append((len(set(a) & rel) / max(1, len(a)), bool(set(a) & rel))); split.append((len(set(b) & rel) / max(1, len(b)), bool(set(b) & rel)))
U, V = np.array(usual, float), np.array(split, float)
out["c3"] = {"precision": [U[:, 0].mean(), V[:, 0].mean()], "any_right_case": [U[:, 1].mean(), V[:, 1].mean()],
             "gain_any": paired_gain(V[:, 1], U[:, 1]), "gain_precision": paired_gain(V[:, 0], U[:, 0])}

# C5
rows = []
for g in [g for g in gold if g["kind"] == "historical"]:
    day = as_of(g["q"])
    same = day is not None and corpus.edition_on(f"{str(day)[:4]}-{str(day)[4:6]}-{str(day)[6:]}") == corpus.edition_on(g["as_of"])
    rows.append((g["q"], day, "right edition" if same else "asks the user" if day is None else "WRONG"))
today = [g for g in gold if g["kind"] in ("plain", "multi", "identifier")]
out["c5"] = {"rows": rows, "false_dates": sum(as_of(g["q"]) is not None for g in today), "n_today": len(today)}

# C4
import psycopg2
import pixeltable_pgserver as pg
con = psycopg2.connect(pg.get_server(tempfile.mkdtemp()).get_uri()); cur = con.cursor()
cur.execute(pathlib.Path("db/schema.sql").read_text())
for y in corpus.YEARS:
    cur.execute("insert into law_edition values (%s,%s)", (y, corpus.EFFECTIVE[y]))
    for c in corpus.clauses(y):
        cur.execute("insert into law_clause values (%s,%s,%s,%s,%s,%s,'x','x')", (y, c["clause"], c["section"], c["section_title"], c["title"], c["text"]))
for row in corpus.lineage_rows():
    cur.execute("insert into clause_lineage values (%s,%s,%s,%s,%s,'r')", row)
cur.execute(pathlib.Path("solutions/c4_moved.sql").read_text())
out["c4"] = cur.fetchall()

# C6 (needs poppler-utils and tesseract)
import shutil
if shutil.which("tesseract") and shutil.which("pdftoppm"):
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
    from bad_scans import LEVELS, read, scan
    from legalrag import parse
    truth = {c["clause"]: c["text"] for c in corpus.clauses(2026)}
    with tempfile.TemporaryDirectory() as folder:
        pdf = pathlib.Path(folder) / "manual.pdf"
        corpus.write_manual_pdf(2026, pdf)
        pages = [read(p, folder) for p in scan(pdf, *LEVELS[0][1:], folder)]
    score = lambda found: [len({c.number for c in found} & set(truth)), sum(truth.get(c.number) == c.text for c in found)]
    out["c6"] = {"strict": score(parse.parse_pages(pages)[0]), "tolerant": score(parse_scan(pages)[0])}
pathlib.Path("results/solutions.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out, indent=1, default=float))
