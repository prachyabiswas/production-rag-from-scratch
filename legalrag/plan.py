"""The smallest possible agent: split a question, search each part, stop at a limit."""
import re

ASK = "how|what|when|where|which|who|why|can|may|do|does|is|are|must|should"
PART = re.compile(rf"[?.]\s+|,?\s+and\s+(?=(?:{ASK})\b)", re.I)


def split_parts(question, found=()):
    """A planner without a model. A language model would also look at what was found."""
    parts = [p.strip(" ?.,") for p in PART.split(question)]
    return [p for p in parts if len(p.split()) > 2] if len(parts) > 1 else []


def research(question, search, plan=split_parts, budget=4):
    """Ask the planner what is still open, search it, and stop at the budget."""
    found, asked = list(search(question)), [question]
    while len(asked) < budget:
        todo = [q for q in plan(question, found) if q not in asked]
        if not todo:
            break
        asked.append(todo[0])
        have = {c["key"] for c in found}
        found += [c for c in search(todo[0]) if c["key"] not in have]
    return found, asked
