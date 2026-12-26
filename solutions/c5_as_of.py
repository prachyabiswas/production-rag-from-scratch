"""Problem C5: read the date that a question is about. Return None when unsure, then ask the user."""
import calendar
import re

MONTHS = {m.lower(): i for i, m in enumerate(calendar.month_name) if m}
M = "|".join(MONTHS)


def as_of(question):
    q = question.lower()
    if m := re.search(rf"\b(\d{{1,2}}) ({M}) (20\d\d)\b", q):
        return int(f"{m[3]}{MONTHS[m[2]]:02d}{int(m[1]):02d}")
    if m := re.search(rf"\b({M}) (20\d\d)\b", q):
        return int(f"{m[2]}{MONTHS[m[1]]:02d}15")          # the middle of the month
    years = set(re.findall(r"\b(?:in|under the|during) (20\d\d)\b", q))
    if len(years) == 1 and not re.search(r"\b(before|after|until|since)\b", q):
        return int(f"{years.pop()}0615")                   # the middle of the year
    return None
