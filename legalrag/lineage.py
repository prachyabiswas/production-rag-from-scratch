"""Clause lineage: follow one rule through every renumbering, split and merge."""
from collections import defaultdict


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
