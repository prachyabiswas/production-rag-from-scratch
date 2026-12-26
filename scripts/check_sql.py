"""Run the schema and the queries on a real PostgreSQL and compare them with the Python code."""
import hashlib
import json
import pathlib
import re
import sys
import tempfile

import psycopg2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from legalrag import corpus
from legalrag.ids import clause_refs
from legalrag.lineage import Lineage

sha = lambda s: hashlib.sha256(s.encode()).hexdigest()


def main():
    import pixeltable_pgserver as pg                      # a PostgreSQL that installs with pip
    server = pg.get_server(tempfile.mkdtemp())
    con = psycopg2.connect(server.get_uri()); cur = con.cursor()
    cur.execute("select version()"); print(cur.fetchone()[0][:40])
    cur.execute(pathlib.Path("db/schema.sql").read_text())
    named = dict(re.findall(r"-- name: (\w+)\n(.*?;)", pathlib.Path("db/queries.sql").read_text(), re.S))
    for y in corpus.YEARS:
        cur.execute("insert into law_edition values (%s,%s)", (y, corpus.EFFECTIVE[y]))
        for c in corpus.clauses(y):
            cur.execute("insert into law_clause values (%s,%s,%s,%s,%s,%s,%s,%s)",
                        (y, c["clause"], c["section"], c["section_title"], c["title"], c["text"], sha(c["text"]),
                         f"manual_{y}.pdf"))
    for row in corpus.lineage_rows():
        cur.execute("insert into clause_lineage values (%s,%s,%s,%s,%s,'reviewer')", row)
    cases = corpus.make_cases(600)
    for c in cases:
        cur.execute("insert into legal_case (case_id,name,decided,outcome,body,sha256) values (%s,%s,%s,%s,%s,%s)",
                    (c["case_id"], c["name"], c["decided"], c["outcome"], c["text"], sha(c["text"])))
        for n in clause_refs(c["text"]):
            cur.execute("insert into case_citation values (%s,%s,%s)", (c["case_id"], corpus.edition_on(c["decided"]), n))
    con.commit()
    L, agree = Lineage(corpus.lineage_rows()), 0
    for c in corpus.clauses(2026):
        cur.execute(named["cases_through_time"], {"edition": 2026, "clause": c["clause"]})
        got = {r[0] for r in cur.fetchall()}
        keys = L.history(f"2026:{c['clause']}")
        want = {k["case_id"] for k in cases if {f"{corpus.edition_on(k['decided'])}:{n}" for n in clause_refs(k["text"])} & keys}
        assert got == want, c["clause"]; agree += 1
    print("SQL and Python lineage agree on", agree, "clauses")
    for day in ("2021-06-01", "2023-06-01", "2026-12-25"):
        cur.execute(named["in_force"], {"day": day, "clause": "5.3"}); print(day, "->", cur.fetchone()[1])
    cur.execute(named["orphans"]); print("unexplained clauses:", cur.fetchall())
    cur.execute(named["cases_through_time"], {"edition": 2026, "clause": "5.3"}); rows = cur.fetchall()
    print(len(rows), "cases for 2026:5.3, by number used:",
          json.dumps({f"{e}:{n}": sum(r[3] == e and r[4] == n for r in rows) for e, n in sorted({(r[3], r[4]) for r in rows})}))
    try:                                                  # the foreign key rejects an impossible citation
        cur.execute("insert into case_citation values (%s, 2020, '5.6')", (cases[0]["case_id"],)); print("NOT rejected")
    except psycopg2.Error as e:
        print("rejected:", str(e).splitlines()[0][:110]); con.rollback()


if __name__ == "__main__":
    main()
