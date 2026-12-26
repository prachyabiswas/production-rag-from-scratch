"""One question, start to finish, with every decision written to the audit record."""
import time
import uuid
from dataclasses import dataclass, field

from .answer import QuoteOnly, build_messages, parse_answer
from .context import assemble
from .guard import Vault
from .verify import check


@dataclass
class Result:
    status: str                                 # answered, no_answer, blocked, sources_only
    claims: list = field(default_factory=list)    # {"text", "sources", "quote"}
    sources: list = field(default_factory=list)
    message: str = ""
    audit: dict = field(default_factory=dict)


class Pipeline:
    def __init__(self, retriever, parents, llm, count, guard=None, finders=None,
                 budget=1500, floor=-9.0, treatment=None, versions=None,
                 log=lambda record: None):
        self.retriever, self.parents, self.llm = retriever, parents, llm
        self.count, self.guard, self.finders = count, guard, finders
        self.budget, self.floor, self.treatment = budget, floor, treatment or {}
        self.versions, self.log = versions or {}, log

    def stream(self, question, as_of):
        """Yield ("stage", text) while working, then ("result", Result)."""
        audit = {"id": str(uuid.uuid4()), "as_of": as_of, "versions": self.versions,
                 "ms": {}}
        clock = time.perf_counter()

        def lap(name):
            nonlocal clock
            now = time.perf_counter()
            audit["ms"][name] = round((now - clock) * 1e3, 1); clock = now

        def done(status, **kw):
            audit["status"] = status
            self.log(audit)
            return "result", Result(status, audit=audit, **kw)

        if self.guard:
            verdict = self.guard(question)
            audit["guard"] = [verdict.stage, verdict.allowed]
            lap("guard")
            if not verdict.allowed:
                yield done("blocked", message="This request was not processed.")
                return
        vault = Vault(*([self.finders] if self.finders else []))
        safe = vault.hide(question)              # only this version goes any further
        audit["question"] = safe

        yield "stage", "Finding the law in force"
        ev = self.retriever(vault.for_search(safe), as_of)
        lap("retrieve")
        best = ev.laws[0].get("rerank", 0.0) if ev.laws else None
        audit["best_score"] = best if best is None else round(best, 2)
        if best is None or best < self.floor:
            yield done("no_answer", message="No clause in the Manual covers this.")
            return
        sources, used = assemble(ev, self.parents, self.budget, self.count)
        audit["sources"], audit["tokens"] = [s.ref for s in sources], used
        yield "stage", f"Reading {len(sources)} sources"

        problems, answer = [], None
        for attempt in (1, 2):                   # one answer, at most one repair
            try:
                if isinstance(self.llm, QuoteOnly):
                    self.llm.sources = sources
                raw = self.llm(build_messages(safe, sources, as_of, problems))
            except Exception as e:               # model down: show the sources anyway
                audit["llm_error"] = type(e).__name__
                yield done("sources_only", sources=sources, message=(
                    "The writing model is unavailable. These sources were found."))
                return
            lap(f"llm_{attempt}")
            yield "stage", "Checking every citation"
            answer, problems = parse_answer(raw)
            if answer:
                problems, audit["warnings"] = check(
                    answer, sources, self.retriever.lineage, self.treatment)
            audit[f"errors_{attempt}"] = list(problems)
            if not problems:
                break
        lap("verify")
        if problems:                             # never show an answer that failed
            yield done("sources_only", sources=sources, message=(
                "The drafted answer failed its citation check. Read the sources."))
            return
        if not answer.answerable:
            yield done("no_answer", sources=sources,
                       message=vault.reveal(answer.missing))
            return
        claims = [c.model_dump() | {"text": vault.reveal(c.text)}
                  for c in answer.claims]
        yield done("answered", claims=claims, sources=sources)

    def ask(self, question, as_of):
        return next(item for kind, item in self.stream(question, as_of)
                    if kind == "result")
