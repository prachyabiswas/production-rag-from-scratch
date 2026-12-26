# 10. Two collections, two stages

*Rules and cases get their own places. The rule is found first, and then it opens the door to its cases.*

**After this chapter you can**

- design a two-stage search in which the first result steers the second
- choose which clause numbers may open the case collection
- explain how an error in the first stage travels, and limit the damage

## Fixed places instead of competition

In one shared index, laws and cases compete for the same five places. With two collections each kind has its own places: here three clauses and five cases. No clause can push out a case, and a growing pile of cases cannot push out the law.

You could reach the same goal with one collection and a field `kind`, by searching twice with a filter. Two collections are cleaner here, because laws and cases have different fields, change at different speeds and are rebuilt separately.

## Law first

The two searches could run side by side with the same question. There is something better: run the law search first, and let its result improve the case search.

![Law first, then the cases that applied that law](images/two_stage.svg)

*The clause that wins the first search becomes the key for the second.*

Why does this work? A case decision often describes people and events and mentions the rule only by number. A sentence such as “The applicant appeals a decision made under clause 5.1” contains no topic at all. Similarity of meaning cannot find it. The clause number finds it with certainty.

> [!NOTE]
> **Measured.** In our data, about 40% of the case decisions are written in this way: they name the clause, but never say what it is about. That share is an assumption built into the test data. The higher it is in your data, the more the clause key helps.

[`legalrag/retrieve.py`](../legalrag/retrieve.py): The two stages. `treatment == "good"` keeps reversed decisions out.

<!-- from: legalrag/retrieve.py -->
```python
@dataclass
class Evidence:
    question: str
    as_of: int
    laws: list = field(default_factory=list)      # matching clauses, best first
    referred: list = field(default_factory=list)  # clauses that the winner points to
    linked: list = field(default_factory=list)    # cases that cite the rule, any number
    related: list = field(default_factory=list)   # cases found by topic only

class Retriever:  # shown in part
    def find_laws(self, question, as_of, k=3):
        in_force = f"valid_from <= {as_of} and valid_to > {as_of}"
        vec, words = self.embed.query(question), searchable(question)
        named = clause_refs(question)
        if named:                                  # the user gave a number: look it up
            where = f"{in_force} and clause in {quoted(named)}"
            exact = self.store.exact("laws", vec, where, k, LAW_OUT)
            if exact:
                return exact
        pool = self.store.search("laws", vec, words, 12, in_force, self.mode, LAW_OUT)
        return self._best(question, pool, k)

    def follow_refs(self, laws):
        """'The fee is set by clause 7.1' does not help a reader who cannot see 7.1."""
        top, have = laws[0], {c["id"] for c in laws}
        ids = [f"L{top['edition']}-{n}" for n in top["refs"]]
        return self.store.fetch("laws", [i for i in ids if i not in have], LAW_OUT)

    def find_cases(self, question, laws, as_of, k=5):
        """Cases that cite the winning clause under any number, then topic matches."""
        top = laws[0]
        keys = self.lineage.history(top["key"])
        usable = f'decided <= {as_of} and treatment == "good"'
        # The question alone is short. The clause text gives the search more to go on.
        vec = self.embed.query(f"{question}\n{top['text']}")
        cites_rule = f"array_contains_any(refs, {quoted(keys)})"
        linked = self.store.exact("cases", vec, f"{usable} and {cites_rule}",
                                  k, CASE_OUT)
        related = []
        if len(linked) < k:                        # a new clause may have no cases yet
            have = {c["id"] for c in linked}
            pool = self.store.search("cases", vec, searchable(question),
                                     k + len(have), usable, "hybrid", CASE_OUT)
            related = [c for c in pool if c["id"] not in have][:k - len(linked)]
        return linked, related
```

Read `find_laws` slowly. It has three layers. If the user named a clause, look it up. Otherwise search with both methods for 12 candidates that are in force on the chosen day. Then let the reranker pick the best three.

## Follow the pointers

Clause 1.2 says: “The fee is set by clause 7.1.” If someone asks how to apply and what it costs, the answer needs both clauses, and they stand in different sections. So the system reads the cross-references of the winning clause and fetches them too.

This is one step through a graph: clauses are the points, references are the lines. Systems that take many such steps are called graph RAG ([Edge and others, 2024](https://arxiv.org/abs/2404.16130)). For most legal questions one step is enough, and it stays easy to explain.

## Which numbers may open the case collection?

The system has read a whole section, so it knows many clause numbers. Should it search the cases with all of them, or only with the winner? We compared three choices.

| Clause keys used for the case search | Keys per question | Cases that apply the right rule |
|---|---:|---:|
| Winning clause only | 3.8 | 69% |
| Winning clause and its references | 4.0 | 69% |
| Whole section and its references | 19.5 | 54% |

The narrow key is better here: read the whole section, but search the cases with the winning clause. The wide key has a use too. When the winning clause has no cases, or when the lawyer wants a broad view, widen the search. On other data the wide key may win. Measure it on yours.

## Fill the empty places honestly

A new clause has no cases yet. Then the system fills the empty places with cases that are only similar in topic. This is useful, but the reader must know the difference. Every case carries a label: **cites this rule** or **same topic only**. The label is shown to the model, to the checker and to the lawyer.

## Errors travel

The second stage trusts the first. If the first stage picks the wrong clause, all five cases will be about the wrong rule, and they will look consistent.

> [!NOTE]
> **Measured.** On everyday questions, the right clause came first in 69% of the questions. The share of cases that applied the right rule was 69%. The two numbers are almost equal. This is no accident: the second stage is as good as the first one lets it be.

Three ways to limit the damage:

- **Improve the first stage before anything else.** One better embedding model lifts both numbers ([chapter 16](16_results.md)).
- **Split the places.** If the first and second clause are close, take three cases for the first and two for the second.
- **Ask.** If two clauses from different sections are close, show both and let the lawyer choose. One click is cheaper than one wrong memo.

### Check yourself

1. Why is the case search filtered by clause and only then ranked by similarity?
2. The question is about a clause that was created three months ago. What will the case panel show?
3. All five cases are about the wrong topic, but they agree with each other. Where is the error?

<details>
<summary>Answers</summary>

1. The clause decides whether a case is about the rule. Similarity only decides which of those cases fits the facts best.
2. Few or no linked cases, then cases marked “same topic only”.
3. Most likely in the law search: it picked the wrong clause.

</details>

---

Previous: [Chunking: search small, read large](09_chunking.md) · [All chapters](README.md) · Next: [Rules that change: clause lineage](11_rules_that_change.md)
