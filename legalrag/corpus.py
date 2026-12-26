"""Build the invented corpus: four editions of a manual, a lineage table, cases, questions."""
import random
import re
from datetime import date, timedelta

from .corpus_data import (CONCEPTS, EDITIONS, EFFECTIVE, MERGES, MULTI, SECTIONS, SPLITS,
                          UNANSWERABLE)

YEARS = sorted(EDITIONS)


def number_of(cid, edition):
    """Clause number of a concept in one edition, or None if it is not there."""
    for sec, cids in EDITIONS[edition].items():
        if cid in cids:
            return f"{sec}.{cids.index(cid) + 1}"
    return None


def text_of(cid, edition):
    """Clause text in force in an edition, with cross-references filled in."""
    c = CONCEPTS[cid]
    text = c.text
    for year in sorted(c.amend):
        if edition >= year:
            text = c.amend[year]
    return re.sub(r"\{([\w.]+)\}", lambda m: number_of(m.group(1), edition) or "(none)", text)


def edition_on(day):
    """Edition in force on an ISO date."""
    live = [y for y in YEARS if EFFECTIVE[y] <= day]
    return live[-1] if live else None


def clauses(edition):
    for sec, cids in EDITIONS[edition].items():
        for i, cid in enumerate(cids, 1):
            yield {"cid": cid, "edition": edition, "section": sec, "section_title": SECTIONS[sec],
                   "clause": f"{sec}.{i}", "title": CONCEPTS[cid].title, "text": text_of(cid, edition)}


def lineage_rows():
    """One row per clause and per step between two editions. This is the client's mapping table."""
    rows = []
    for old, new in zip(YEARS, YEARS[1:]):
        now = {c for cs in EDITIONS[new].values() for c in cs}
        before = {c for cs in EDITIONS[old].values() for c in cs}
        used = set()
        for cid in [c for cs in EDITIONS[old].values() for c in cs]:
            src = number_of(cid, old)
            heirs = SPLITS.get((cid, new), [])
            merged = [k for (k, y), v in MERGES.items() if y == new and cid in v]
            if cid in now:
                dst, same_text = number_of(cid, new), text_of(cid, old) == text_of(cid, new)
                kind = "same" if src == dst and same_text else (
                    "renumbered" if same_text else "amended")
                rows.append((old, src, new, dst, kind)); used.add(cid)
            elif heirs or merged:
                for h in heirs or merged:
                    rows.append((old, src, new, number_of(h, new), "split" if heirs else "merged"))
                    used.add(h)
            else:
                rows.append((old, src, new, None, "repealed"))
        for cid in sorted(now - before - used):
            rows.append((old, None, new, number_of(cid, new), "new"))
    return rows


def ancestors(cid):
    """All concepts whose cases stay relevant for this concept (itself, split and merge parents)."""
    out = {cid}
    out |= {p for (p, _), kids in SPLITS.items() if cid in kids}
    for (k, _), olds in MERGES.items():
        if k == cid:
            out |= set(olds)
    return out


# ---------------------------------------------------------------- cases
OFFICES = ["Harbour City", "Eastfield", "Port Lorne", "Granholm", "Westmere"]
JOBS = ["nurse", "software developer", "civil engineer", "chef", "accountant", "teacher", "welder",
        "laboratory technician", "interpreter", "warehouse manager", "dentist", "graphic designer"]
GENERIC = [
    "The burden of proof rests on the applicant, who must establish each fact by the greater weight of the evidence.",
    "We reviewed the whole record again and are not bound by the reasoning of the first officer.",
    "The parties did not dispute the chronology, and no hearing was requested.",
    "Assertions of counsel are not evidence, and the record must speak for itself.",
    "The officer's notes are brief, but they identify the ground of the decision clearly.",
    "New arguments raised for the first time on appeal were considered in the interest of fairness.",
    "This decision applies the Manual as it stood on the date of the decision below.",
    "We express no view on any other ground that the officer might have relied on.",
]


def make_cases(n=600, seed=7, terse_share=0.4):
    """Synthetic appeal decisions. Each cites the clause number that was in force on its own date."""
    rng = random.Random(seed)
    start, end = date(2020, 2, 1), date(2026, 10, 31)
    weight = {cid: rng.choice([1, 1, 2, 3]) for cid in CONCEPTS}
    out = []
    for i in range(n):
        day = (start + timedelta(days=rng.randrange((end - start).days))).isoformat()
        ed = edition_on(day)
        pool = [c for cs in EDITIONS[ed].values() for c in cs]
        main = rng.choices(pool, [weight[c] for c in pool])[0]
        cited = [main]
        if rng.random() < 0.3:
            mates = [c for c in EDITIONS[ed][int(number_of(main, ed).split(".")[0])] if c != main]
            if mates:
                cited.append(rng.choice(mates))
        c, won = CONCEPTS[main], rng.random() < 0.45
        name = "-".join(rng.choice("ABCDEFGHJKLMNPRSTVWYZ") for _ in range(rng.choice([2, 3]))) + "-"
        num = number_of(main, ed)
        cite = rng.choice([f"clause {num}", f"Clause {num} of the Manual", f"cl. {num}"])
        extra = f" See also clause {number_of(cited[1], ed)}." if len(cited) > 1 else ""
        head = f"Matter of {name}, No. {24000 + i} ({rng.choice(OFFICES)} Review Office, {day})."
        verdict = "The appeal is allowed." if won else "The appeal is dismissed."
        terse = rng.random() < terse_share
        if terse:      # a passage that names the clause but never says what it is about
            g = rng.sample(GENERIC, 3)
            body = (f"The applicant appeals a decision made under {cite}. {g[0]} {g[1]}{extra} {g[2]} "
                    f"Having applied clause {num} to the record, we reach our own conclusion. {verdict}")
        else:
            job = rng.choice(JOBS)
            who = (f"The case began when {'an' if job[0] in 'aeiou' else 'a'} {job} from "
                   f"{rng.choice(OFFICES)} received a refusal.")
            body = (f"{who} The question was {c.topic}. {c.fact} The officer decided the case under {cite}."
                    f"{extra} {rng.choice(GENERIC)} {c.grant if won else c.deny} {verdict}")
        out.append({"case_id": f"C{24000 + i}", "name": f"Matter of {name}", "decided": day,
                    "outcome": "allowed" if won else "dismissed", "text": f"{head} {body}",
                    "_concepts": cited, "_terse": terse})
    return out


# ---------------------------------------------------------------- questions
HISTORICAL = [      # (question, as-of date, concept, fact that must appear)
    ("How much did Form N-210 cost in March 2021?", "2021-03-15", "FEE.table", "410 marks"),
    ("What was the fee for Form N-129E in 2023?", "2023-06-01", "FEE.table", "460 marks"),
    ("What did Form N-339 cost on 1 February 2024?", "2024-02-01", "FEE.table", "370 marks"),
    ("In August 2023, how long could a D-4 spouse keep working while a renewal was pending?",
     "2023-08-10", "D4.renew", "540 days"),
    ("In 2025, was there an automatic extension for a D-4 spouse who renewed in time?",
     "2025-05-20", "D4.renew", "540 days"),
    ("In 2021, did a future student need a bridge extension before the course began?",
     "2021-09-01", "STU.bridge", "separate request"),
    ("In 2022, before July, was a person stranded by the border closure in lawful status?",
     "2022-05-01", "VIO.relief", "2020 border closure"),
    ("In 2020, could a worker return on an expired visa after a two-week trip next door?",
     "2020-10-10", "TRV.short", "30 days or less"),
    ("Under the 2020 rules, when could a W-1 worker start with a new employer?",
     "2020-12-01", "PORT.start", "as soon as"),
    ("In 2021, how were days abroad treated for the six-year limit?",
     "2021-06-01", "SIX.limit", "do not count"),
]


def golden():
    """The answer key: questions with the clauses (and, by concept, the cases) that answer them."""
    qs, live = [], [c for cs in EDITIONS[2026].values() for c in cs]
    for cid in live:
        for q in CONCEPTS[cid].q:
            qs.append({"kind": "plain", "q": q, "need": [cid], "as_of": None})
        qs.append({"kind": "identifier", "q": f"What does clause {number_of(cid, 2026)} of the Manual say?",
                   "need": [cid], "as_of": None})
    qs += [{"kind": "multi", "q": q, "need": need, "as_of": None} for q, need in MULTI]
    qs += [{"kind": "historical", "q": q, "need": [cid], "as_of": day, "must": must}
           for q, day, cid, must in HISTORICAL]
    qs += [{"kind": "none", "q": q, "need": [], "as_of": None} for q in UNANSWERABLE]
    for i, row in enumerate(qs):
        row["qid"] = f"Q{i:03d}"
    return qs


# ---------------------------------------------------------------- the PDF the parser must read
def write_manual_pdf(edition, path):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
    h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=13, leading=17, spaceBefore=12, spaceAfter=6)
    h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.5, leading=14, spaceBefore=8, spaceAfter=3)
    p = ParagraphStyle("p", fontName="Helvetica", fontSize=10, leading=14)

    def furniture(canvas, doc):
        canvas.setFont("Helvetica", 8)
        canvas.drawString(56, A4[1] - 34, "Northmark Migration Service")
        canvas.drawRightString(A4[0] - 56, A4[1] - 34, f"Migration Manual, {edition} edition")
        canvas.drawCentredString(A4[0] / 2, 28, f"Page {doc.page}")

    flow, seen = [], None
    for c in clauses(edition):
        if c["section"] != seen:
            seen = c["section"]
            flow.append(Paragraph(f"Section {seen}. {c['section_title']}", h1))
        flow += [Paragraph(f"Clause {c['clause']}&nbsp;&nbsp; {c['title']}", h2), Paragraph(c["text"], p),
                 Spacer(1, 2)]
    SimpleDocTemplate(str(path), pagesize=A4, leftMargin=56, rightMargin=56, topMargin=60, bottomMargin=54,
                      title=f"Northmark Migration Manual {edition}", invariant=1
                      ).build(flow, onFirstPage=furniture, onLaterPages=furniture)
