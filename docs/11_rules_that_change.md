# 11. Rules that change: clause lineage

*A number is not a rule. Follow the rule through its numbers, and always know which edition was in force.*

**After this chapter you can**

- store citations so that a number can never be confused with a rule
- walk a lineage graph on paper, in Python and in SQL
- build a first mapping table when the client has none

## One rule, three numbers

| | 2020 | 2022 | 2026 |
|---|---|---|---|
| The same rule | 5.1 | 5.2 | 5.3 |

Good clients have a table like this one. With it, the method has three steps. Find the clause in the law of today: it is 5.3. Look up what it was called in 2020, and search the cases of 2020 for 5.1. Look up 2022, and search the cases of 2022 for 5.2.

Notice the words “the cases of 2020”. The year belongs to the search. If you only collect the numbers {5.1, 5.2, 5.3} and search all cases for any of them, you get cases about other rules, because every one of these numbers existed in every year and meant something else.

> [!NOTE]
> **Measured.** On questions about clauses whose number has changed (42 questions), quality of the case ranking (nDCG@5, 1.0 is perfect, explained in [chapter 15](15_evaluation.md)):
>
> | Case search | nDCG@5 |
> |---|---:|
> | By topic only, hybrid | 0.51 |
> | Today's number, 5.3 | 0.58 |
> | All numbers, year ignored | 0.62 |
> | Each number only in its own edition | 0.69 |

## One change in the data solves it

Never store a bare clause number with a case. Store the number together with the edition that was in force: `2020:5.1`. The edition follows from the date of the decision.

[`legalrag/chunk.py`](../legalrag/chunk.py): The line that builds `refs` is the most important line of the project.

<!-- from: legalrag/chunk.py -->
```python
def build_case_chunks(cases, edition_on):
    """Cases keep their citations as versioned keys: '2020:5.1', never a bare '5.1'."""
    rows = []
    for c in cases:
        edition = edition_on(c["decided"])
        rows.append({
            "id": c["case_id"], "name": c["name"], "edition": edition,
            "decided": int(c["decided"].replace("-", "")), "outcome": c["outcome"],
            "treatment": c.get("treatment", "good"), "text": c["text"],
            "refs": [f"{edition}:{n}" for n in clause_refs(c["text"])],
            "sparse_text": searchable(c["text"])})
    return rows
```

Now a number is a real key. `2020:5.3` and `2026:5.3` are different strings, and confusion is impossible.

## The lineage graph

Each version of each clause is a point. Each row of the client's table is a line from an old version to a new one. Six things can happen to a clause between two editions:

| Kind | Example from the Manual | Effect on the search |
|---|---|---|
| Same | 1.1 stays 1.1 | One line |
| Renumbered | 2020:5.1 becomes 2022:5.2 | One line, new number |
| Amended | 2024:1.5 becomes 2026:1.5 with a new text | One line, but old cases applied an old text |
| Split | 2020:3.1 becomes 2022:3.1 and 2022:3.2 | Two lines out |
| Merged | 2020:9.1 and 2020:9.2 become 2022:9.1 | Two lines in |
| Repealed or new | 2020:2.3 ends. 2026:5.1 begins | No line |

[`legalrag/lineage.py`](../legalrag/lineage.py): The whole idea fits on half a page.

<!-- from: legalrag/lineage.py -->
```python
class Lineage:
    """rows: (old_edition, old_clause, new_edition, new_clause, kind).
    A clause of None marks a rule that is new or repealed."""

    def __init__(self, rows):
        self.back, self.fwd, self.kind = defaultdict(set), defaultdict(set), {}
        for old_ed, old, new_ed, new, kind in rows:
            a, b = f"{old_ed}:{old}", f"{new_ed}:{new}"
            if old and new:
                self.back[b].add(a); self.fwd[a].add(b)
            self.kind[(a if old else None, b if new else None)] = kind

    @staticmethod
    def _walk(start, edges):
        seen, stack = {start}, [start]
        while stack:
            for nxt in edges[stack.pop()] - seen:
                seen.add(nxt); stack.append(nxt)
        return seen

    def history(self, key):
        """'2026:5.3' -> {'2026:5.3', '2024:5.2', '2022:5.2', '2020:5.1'}"""
        return self._walk(key, self.back)

    def successors(self, key):
        """Where an old clause lives now. No key of today's edition means repealed."""
        return self._walk(key, self.fwd)
```

#### Worked example: Walk the graph by hand

Rows of the table: 2020:5.1 → 2022:5.2, 2022:5.2 → 2024:5.2, 2024:5.2 → 2026:5.3.

Start: seen = {2026:5.3}, to visit = [2026:5.3].

Visit 2026:5.3. Its older version is 2024:5.2. New, so add it.

Visit 2024:5.2. Its older version is 2022:5.2. Add it.

Visit 2022:5.2. Its older version is 2020:5.1. Add it.

Visit 2020:5.1. Nothing older. Stop.

Result: {2026:5.3, 2024:5.2, 2022:5.2, 2020:5.1}. The case filter becomes `array_contains_any(refs, ["2026:5.3", "2024:5.2", "2022:5.2", "2020:5.1"])`. The search needs one query, not one per year.

## The same walk in SQL

PostgreSQL can walk the graph itself. Use this for reports, and as an independent check of the Python code.

[`db/queries.sql`](../db/queries.sql): A recursive query. A test checks that SQL and Python agree for all 48 clauses.

<!-- from: db/queries.sql -->
```sql
-- name: cases_through_time
-- Every good case that applied this rule, under any number it ever had.
WITH RECURSIVE history (edition, clause_no) AS (
    SELECT %(edition)s::int, %(clause)s::text
    UNION
    SELECT l.old_edition, l.old_clause
    FROM   clause_lineage l
    JOIN   history h ON l.new_edition = h.edition AND l.new_clause = h.clause_no
    WHERE  l.old_clause IS NOT NULL)
SELECT k.case_id, k.name, k.decided, h.edition, h.clause_no
FROM   history h
JOIN   case_citation USING (edition, clause_no)
JOIN   legal_case k USING (case_id)
WHERE  k.treatment = 'good'
ORDER  BY k.decided DESC;
```

## Which edition applies?

There are three dates, and beginners use the wrong one.

- **The date of the decision** tells you which edition a case cites. Use it during ingestion.
- **The date the user asks about** tells you which law to quote. This is the parameter `as_of`. The default is today, but a lawyer who works on a filing from 2023 needs the law of 2023.
- **The filing date** may decide which law applies to a person. New rules often apply only to filings after a certain day. That is a legal question. Show the dates and let the lawyer decide.

> [!NOTE]
> **Measured.** Ten questions about the past, such as “How much did Form N-210 cost in March 2021?”: with the filter set to today, 30% found the right fact. With `as_of` set to the date in the question, all ten did.
>
> The opposite error is worse. When all four editions were searched **without** any date filter, the first result was an outdated version in 93% of the questions. The four versions of a clause are nearly identical, so they also filled the top five: on average it held only 2.0 different rules.

## Good law

Lineage has a twin for cases. A decision can be reversed or overruled by a later one. Its text stays the same and its status changes. We keep the status in `treatment` and filter on it, and we check it again just before an answer is shown, because the index may be older than the status. A decision that is real, relevant and correctly cited can still be worthless, because a higher court has reversed it.

Where does the status come from? Commercial legal databases sell it as a citator service. If the client has a subscription, ask whether its terms allow this use. If not, say clearly on the screen that the status was not checked.

## No mapping table? Propose one

Many clients have no such table. You can build a first draft by comparing editions: for each old clause, find the most similar new clause.

> [!NOTE]
> **Measured.** Between consecutive editions there are 137 old clauses to match. The most similar new clause was the right heir in 99.3%. If both the vectors and the letters agree (similarity above 0.9 each), the match can be accepted automatically. That covered 95% of the clauses without a single error. Seven clauses remained for a person, among them every split, merge and repeal.
>
> The one error was a merged clause, which the program took for a repealed one. Real amendments change more words than our invented ones, so expect more work for people.

> [!IMPORTANT]
> Let the machine propose and let a lawyer approve. A wrong line in this table silently corrupts every answer that crosses it. That is why the table has a column `approved_by`.

### Check yourself

1. A case decided in 2023 cites “clause 5.2”. Write its versioned key, using the four editions of the Manual.
2. Why must `history` follow *all* older versions, and not only one?
3. The client sends a table with only two columns, “old number” and “new number”. What do you ask for?

<details>
<summary>Answers</summary>

1. 2022:5.2, because the 2022 edition was in force until 31 March 2024.
2. After a merge a clause has several parents, and cases on each of them stay relevant.
3. The edition or date of both numbers. Without it, 5.3 is ambiguous.

</details>

---

Previous: [Two collections, two stages](10_two_stage_retrieval.md) · [All chapters](README.md) · Next: [The context budget](12_context_budget.md)
