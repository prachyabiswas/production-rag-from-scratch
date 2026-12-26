"""Two-stage retrieval: find the law first, then the cases that applied that law."""
from dataclasses import dataclass, field

from .ids import clause_refs, searchable

LAW_OUT = ("text", "parent_id", "key", "clause", "edition", "refs")
CASE_OUT = ("text", "name", "decided", "outcome", "treatment", "refs", "edition")


@dataclass
class Evidence:
    question: str
    as_of: int
    laws: list = field(default_factory=list)      # matching clauses, best first
    referred: list = field(default_factory=list)  # clauses that the winner points to
    linked: list = field(default_factory=list)    # cases that cite the rule, any number
    related: list = field(default_factory=list)   # cases found by topic only


def quoted(items):
    return "[" + ", ".join(f'"{i}"' for i in sorted(items)) + "]"


class Retriever:
    def __init__(self, store, embed, rerank, lineage, mode="hybrid"):
        self.store, self.embed, self.lineage = store, embed, lineage
        self.rerank, self.mode = rerank, mode      # rerank=None: no reranker

    def _best(self, question, rows, k):
        if not rows or self.rerank is None:
            return rows[:k]
        scores = self.rerank.scores(question, [r["text"] for r in rows])
        order = sorted(range(len(rows)), key=lambda i: -scores[i])
        return [rows[i] | {"rerank": float(scores[i])} for i in order[:k]]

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

    def __call__(self, question, as_of, k_law=3, k_case=5):
        ev = Evidence(question, as_of)
        ev.laws = self.find_laws(question, as_of, k_law)
        if ev.laws:
            ev.referred = self.follow_refs(ev.laws)
            ev.linked, ev.related = self.find_cases(question, ev.laws, as_of, k_case)
        return ev
