# 8. From messy documents to a system of record

*The model gets the attention. The data decides the result.*

**After this chapter you can**

- list what must be stored about every document, and why
- read a structured PDF into sections and clauses, and prove that nothing was lost
- say what a bad scan destroys, and which check notices it
- explain why PostgreSQL and Milvus are both needed

Some clients hand over clean documents. Plan for the normal case, in which nobody has cleaned anything.

## Get the documents the right way

Prefer an official interface to scraping web pages. For US law there are good ones: the eCFR offers the federal regulations with their history, the Federal Register publishes each change with its effective date, and CourtListener offers court decisions. Read the terms of use, and respect the limits.

For every document, store five things besides the text:

| Store | Because |
|---|---|
| The original file, unchanged | You will improve the parser and must run it again |
| Source address and retrieval date | A lawyer will ask where it came from |
| Effective date, and end date if known | The same clause has several versions |
| A hash of the content | If nothing changed, do nothing |
| Kind and authority | Law or case, binding or not |

## Reading a structured PDF

A PDF does not contain sections. It contains letters at positions on pages. Page headers, footers and page breaks interrupt the text. The parser must rebuild the structure:

1. Read the lines of each page.
2. Remove lines that repeat on most pages, such as headers and page numbers.
3. Walk through the lines with a **state machine**. A line that matches “Section 5. …” opens a section. A line that matches “Clause 5.3 …” opens a clause. Every other line belongs to whatever is open.
4. A page break changes nothing. The open clause simply continues.

[`legalrag/parse.py`](../legalrag/parse.py): The heart of the parser. Digits are masked, so that “Page 3” and “Page 4” count as the same line.

<!-- from: legalrag/parse.py -->
```python
SECTION = re.compile(r"^Section\s+(\d+)\.\s+(.+)$")
CLAUSE = re.compile(r"^Clause\s+(\d+\.\d+)\s+(.+)$")

def drop_furniture(pages, share=0.6):
    """Remove headers and footers: lines that repeat on most pages, digits masked."""
    def mask(line):
        return re.sub(r"\d+", "#", line)
    seen = Counter(m for lines in pages for m in {mask(ln) for ln in lines})
    limit = max(2, share * len(pages))
    return [[ln for ln in lines if seen[mask(ln)] < limit] for lines in pages]

def parse_pages(pages):
    """A state machine. A clause stays open across a page break until a new heading."""
    clauses, orphans, section, title, current = [], [], None, "", None
    for page_no, lines in enumerate(drop_furniture(pages), 1):
        for line in lines:
            if m := SECTION.match(line):
                section, title, current = int(m[1]), m[2], None
            elif m := CLAUSE.match(line):
                current = Clause(m[1], m[2], section, title, [page_no])
                clauses.append(current)
            elif current is not None:
                current.text = f"{current.text} {line}".strip()
                if page_no not in current.pages:
                    current.pages.append(page_no)
            elif section is not None:
                title = f"{title} {line}"            # a section title that wrapped
            else:
                orphans.append((page_no, line))
    return clauses, orphans
```

Then distrust your own parser.

[`legalrag/parse.py`](../legalrag/parse.py): Cheap checks that catch most silent errors.

<!-- from: legalrag/parse.py -->
```python
def validate(clauses, orphans):
    """Fail loudly. A silent parsing error becomes a wrong legal answer later."""
    problems = [f"line outside any clause, page {p}: {ln[:50]}" for p, ln in orphans]
    expected = {}
    for c in clauses:
        expected[c.section] = expected.get(c.section, 0) + 1
        if c.number != f"{c.section}.{expected[c.section]}":
            problems.append(f"clause {c.number} is out of sequence")
        if len(c.text.split()) < 8:
            problems.append(f"clause {c.number} is suspiciously short")
        if c.text and c.text[-1] not in ".;:":
            problems.append(f"clause {c.number} ends without punctuation")
    return problems
```

> [!NOTE]
> **Measured.** The four editions are written as real PDF files and read back. All 185 clauses are recovered letter by letter, including those that run over a page break. A test deletes one clause on purpose, and the validator reports it.

Real documents are harder. Titles wrap over two lines, tables carry fees, footnotes hide exceptions. The method stays the same: rules for the structure, checks for the result, and a person for the rest.

## What a bad scan does

A scan has no text at all, only a picture. A text recognition program (OCR) guesses the letters. We printed the Manual, spoiled the pages like an old office scanner, and read them back with an open OCR program. `scripts/bad_scans.py` repeats the experiment.

| Source | Words that look like words, median page | Clauses found, of 48 | Text exactly right | Messages from the validator |
|---|---:|---:|---:|---:|
| Text layer of the PDF | 96% | 48 | 48 | 0 |
| Good scan, 200 dpi | 96% | 47 | 46 | 1 |
| Office scan, 100 dpi | 91% | 30 | 2 | 26 |
| Fax, 72 dpi | 82% | 1 | 0 | 44 |
| Bad fax, 60 dpi | 81% | 0 | 0 | 122 |

Read the row of the good scan first. The page looks perfect to a person. OCR added a single dot after a number: “Clause 2.3. When studies may begin”. The parser did not recognise this heading, and clause 2.3 disappeared into the text of clause 2.2. No program crashed. The validator noticed, because 2.4 cannot follow 2.2. This is why you write validators. Problem C6 in [the problems](90_problems.md) asks you to repair the parser.

Now look at the second column. It falls slowly while the clauses are already gone. A cheap test of this kind is still useful as a first alarm:

[`legalrag/quality.py`](../legalrag/quality.py): The share of tokens that look like words. It knows nothing about meaning.

<!-- from: legalrag/quality.py -->
```python
def readable_share(text):
    """Share of tokens that look like words: letters, a vowel, and no odd fragment."""
    tokens = text.split()
    if not tokens:
        return 0.0
    good = 0
    for t in tokens:
        core = re.sub(r"[^A-Za-z]", "", t).lower()
        whole = len(core) > 2 or core in SMALL
        if WORD.match(t) and re.search(r"[aeiouy]", core) and whole:
            good += 1
        elif FINE.fullmatch(t):              # acronyms, years and list numbers
            good += 1
    return good / len(tokens)
```

> [!NOTE]
> **Measured.** Every page of the clean Manual scores at least 93.3%, and no page of the office scan reaches 92%. For this material a page below 93% goes to a queue: scan it again, use a better OCR program, or let a person type it. It does not go into the index. On your documents the line will stand somewhere else, so measure it on pages that you know.

## Curate for the machine

If a client asks for one piece of advice, give this one: curate your data. Text that is formatted for human eyes is not the best input for a model, and converting it to Markdown is an easy step.

Here is the same clause twice. The first is what a PDF gives you: the heading at the bottom of one page, the text on the next, and three lines of page furniture between them. The second is what the system should store.

**Before: the raw lines around a page break in the PDF**

```text
withdrawal cancels it.
Clause 6.5 Children who turn 21
Northmark Migration Service
Migration Manual, 2026 edition
Page 4
A child's age is reduced by the number of days the Form N-88 was pending. If the result is
under 21 on the date a visa number becomes available, the child still counts as a child,
```

**After: curated**

```markdown
---
key: "2026:6.5"
section: "6. Residence Queue and Priority Dates"
title: "Children who turn 21"
valid_from: 2026-01-01
source: manual_2026.pdf, pages 3 and 4
---
A child's age is reduced by the number of days the Form N-88 was pending. If the result
is under 21 on the date a visa number becomes available, the child still counts as a
child, provided residence is sought within one year.
```

## Two databases, two jobs

| PostgreSQL | Milvus |
|---|---|
| The truth: texts, dates, citations, lineage, audit log | A search index that can be thrown away and rebuilt |
| Exact questions: which clause was in force on that day? | Vague questions: which clause is about this? |
| Constraints reject impossible data | Accepts whatever you insert |
| Backed up every day | Rebuilt from PostgreSQL |

[`db/schema.sql`](../db/schema.sql): The core of the schema. It was run on PostgreSQL 16.

<!-- from: db/schema.sql -->
```sql
CREATE TABLE law_clause (
    edition     int  REFERENCES law_edition,
    clause_no   text CHECK (clause_no ~ '^\d+\.\d+$'),
    section_no  int  NOT NULL,
    section_title text NOT NULL,
    title       text NOT NULL,
    body        text NOT NULL,
    sha256      text NOT NULL,              -- unchanged text is not embedded again
    source_file text NOT NULL,
    PRIMARY KEY (edition, clause_no)
);

CREATE TABLE clause_lineage (               -- the client's mapping, one row per step
    old_edition int,
    old_clause  text,                       -- NULL: the clause is new
    new_edition int NOT NULL,
    new_clause  text,                       -- NULL: the clause was repealed
    kind        text NOT NULL CHECK (kind IN
                ('same','renumbered','amended','split','merged','new','repealed')),
    approved_by text,                       -- a lawyer signs every row except 'same'
    FOREIGN KEY (old_edition, old_clause) REFERENCES law_clause (edition, clause_no),
    FOREIGN KEY (new_edition, new_clause) REFERENCES law_clause (edition, clause_no),
    CHECK (old_clause IS NOT NULL OR new_clause IS NOT NULL)
);
CREATE INDEX ON clause_lineage (new_edition, new_clause);

CREATE TABLE legal_case (
    case_id   text PRIMARY KEY,
    name      text NOT NULL,
    decided   date NOT NULL,
    outcome   text NOT NULL,
    authority text NOT NULL DEFAULT 'persuasive'
              CHECK (authority IN ('binding','persuasive')),
    treatment text NOT NULL DEFAULT 'good' CHECK (treatment IN
              ('good','questioned','reversed','overruled')),
    body      text NOT NULL,
    sha256    text NOT NULL
);

CREATE TABLE case_citation (                -- which rule of which edition was applied
    case_id   text REFERENCES legal_case ON DELETE CASCADE,
    edition   int,
    clause_no text,
    PRIMARY KEY (case_id, edition, clause_no),
    FOREIGN KEY (edition, clause_no) REFERENCES law_clause   -- a typo fails here
);
CREATE INDEX ON case_citation (edition, clause_no);
```

The most useful line is the foreign key in `case_citation`. A case can only cite a clause that existed in that edition. If OCR turns 5.1 into 5.7, or a date is wrong, the database refuses the row and you learn about the error during ingestion.

**What PostgreSQL answers when a case claims to cite clause 5.6 of the 2020 edition**

```text
ERROR: insert or update on table "case_citation" violates foreign key constraint
```

## Ingestion that you can run twice

A pipeline is **idempotent** when a second run changes nothing. Three rules make it so. The key of a clause is built from its place in the law, such as `L2026-5.3`, not from a counter. The hash decides whether a text must be embedded again. And writes use “insert or replace”. Then a crash in the middle is harmless: start it again.

> [!WARNING]
> **Common mistake.** Deleting old editions to “keep the index clean”. Old cases need the old text, and a lawyer may ask what the law said in 2021. Mark the end date, and filter.

### Check yourself

1. Why is the original PDF kept, although all its text is in the database?
2. The validator says that clause 7.4 is out of sequence. Name two possible causes.
3. Milvus loses its disk. What do you lose?

<details>
<summary>Answers</summary>

1. A better parser needs the original, and a lawyer may want to see the page.
2. The heading of 7.3 was not recognised, or 7.3 was removed from the document.
3. Some hours. The index is rebuilt from PostgreSQL.

</details>

---

Previous: [Fusion and reranking](07_fusion_and_reranking.md) · [All chapters](README.md) · Next: [Chunking: search small, read large](09_chunking.md)
