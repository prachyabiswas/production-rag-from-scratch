# 12. The context budget

*The model reads what you give it, all of it, and nothing else. Decide what gets in, in which order, and what stays out.*

**After this chapter you can**

- write a token budget for a real request
- separate the question “what gets in” from the question “in which order”
- prune without ever cutting a legal rule in half
- make follow-up questions work

**Context engineering** means deciding exactly what the model gets to read: which texts, how much, in which order and with which labels. The prompt is only its last step.

## The budget

Everything shares one window:

```math
\text{window}\;\ge\;\text{instructions}+\text{history}+\text{question}+\text{sources}+\text{answer}
```

#### Worked example: A budget for one request

You decide to spend at most 8,000 tokens per question, to keep it fast and cheap, although the model could read far more.

| Part | Tokens |
|---|---:|
| Instructions and answer format | 700 |
| The last two turns of the conversation | 800 |
| The question | 100 |
| Reserved for the answer | 1,200 |
| Safety margin | 200 |
| **Left for sources** | **5,000** |

$`8000-(700+800+100+1200+200)=5000`$.

If a typical section has 1,500 tokens and a case 600, you can afford one section, two extra clauses of 250, and $`(5000-1500-500)/600=5`$ cases.

Reserve the answer first. If the sources eat the whole window, the answer stops in the middle of a sentence.

## Priority and position are two questions

The simple rule is: if the context is too long, remove text from the bottom. The last case is the least relevant, so it goes first. This is called pruning, and for legal text it is safer than summarising.

We make the rule more precise. Every unit of text gets a **priority**, which decides whether it gets in, and a **position**, which decides where it stands. The winning clause has the highest priority, but in the prompt it stands at its natural place inside its section, because law is easier to read in order.

![Choose by priority, print by position](images/budget.svg)

*Units are chosen from the top of the left list. The red line is the budget.*

[`legalrag/context.py`](../legalrag/context.py): `add` skips anything that is already there, so no text is paid for twice.

<!-- from: legalrag/context.py -->
```python
@dataclass
class Source:
    ref: str          # "2026:5.3" or a case id: what the audit log stores
    kind: str         # "law" or "case"
    label: str        # what the reader sees
    text: str
    priority: int     # 0 is kept longest
    position: int     # order inside the prompt
    cites: tuple = () # for a case: its versioned clause keys, such as ("2020:5.1",)
    sid: str = ""     # "S1", "S2", ...: the only names the model may cite

def candidates(ev, parents):
    """Every unit that could enter the prompt, with a priority and a position."""
    units, seen = [], set()

    def add(ref, kind, label, text, priority, position, cites=()):
        if ref not in seen:
            seen.add(ref)
            units.append(Source(ref, kind, label, text, priority, position,
                                tuple(cites)))

    def add_clause(c, priority, position):
        """The whole clause from its parent, even if the search found only a part."""
        full = next(x for x in parents[c["parent_id"]]["clauses"]
                    if x["number"] == c["clause"])
        add(c["key"], "law", f"Clause {c['clause']} {full['title']}", full["text"],
            priority, position)

    if not ev.laws:
        return units
    top = ev.laws[0]
    section = parents[top["parent_id"]]
    matched = {c["key"] for c in ev.laws}
    for i, c in enumerate(section["clauses"]):        # the whole parent, in order
        key = f"{section['edition']}:{c['number']}"
        rank = 0 if key == top["key"] else 2 if key in matched else 4
        add(key, "law", f"Clause {c['number']} {c['title']}", c["text"], rank, 100 + i)
    for i, c in enumerate(ev.referred):               # clauses the winner points to
        add_clause(c, 1, 200 + i)
    for i, c in enumerate(ev.laws[1:]):               # other matches, clause only
        add_clause(c, 3, 300 + i)
    for i, c in enumerate(ev.linked + ev.related):
        link = "cites this rule" if i < len(ev.linked) else "same topic only"
        d = str(c["decided"])
        label = (f"{c['name']} {c['id']}, {d[:4]}-{d[4:6]}-{d[6:]}, "
                 f"{c['outcome']}, {link}")
        add(c["id"], "case", label, c["text"], 3 if i == 0 else 5 + i, 400 + i,
            c["refs"])
    return units

def assemble(ev, parents, budget, count):
    """Fill the budget from the most important unit down. Whole units only."""
    kept, used = [], 0
    for u in sorted(candidates(ev, parents), key=lambda u: (u.priority, u.position)):
        cost = count(u.label) + count(u.text) + 8     # 8 for the wrapper tags
        if used + cost <= budget:
            kept.append(u); used += cost
    kept.sort(key=lambda u: u.position)
    for i, u in enumerate(kept, 1):
        u.sid = f"S{i}"
    return kept, used
```

## Watch it work

The question is: “How does a dependent spouse apply for the work card and how much does it cost?” The same evidence was packed with four different budgets.

| Budget | Used | What the model gets to read |
|---:|---:|---|
| 300 | 262 | Clauses 1.1, 1.2 and **7.1** |
| 500 | 490 | Clauses 1.1, 1.2, 1.3 and 7.1, one case |
| 800 | 799 | All of Section 1, clause 7.1, two cases |
| 1500 | 1257 | All of Section 1, clause 7.1, five cases |

Even with the smallest budget the model has everything that it needs: how to apply (1.2), who qualifies (1.1) and the fee (7.1). The fee clause survives because the winning clause points to it, so it has priority 1. A simple “cut from the bottom” would have dropped it.

## Three rules for legal text

**Whole units only.** Half a clause is dangerous. “The holder may work for any employer” reads very differently without its next sentence. A unit goes in complete or stays out.

**Quote before you summarise.** A summary is a new text written by a model, and it can change “may” to “must”. If you have to shorten a long case, select sentences from it and copy them. Keep the pointer to the original.

**Label everything.** Each source gets a short name such as S1, its kind and a title. The model may cite only these names. For a case the label also says whether it cites the rule or only shares the topic.

**What one source looks like in the prompt**

```xml
<source id="S6" type="law" label="Clause 7.1 Fee schedule">
Form N-210 costs 520 marks on paper and 470 marks online. ...
</source>
```

## Order matters

Tests with many models showed that text in the middle of a long input is used less well than text at the beginning or the end ([Liu and others, 2023](https://arxiv.org/abs/2307.03172)). So keep the context short, put the law first, and put the question at the very end, close to where the answer begins.

There is also a money reason for a fixed order. Many providers charge less for a prompt whose beginning is identical to an earlier one. Put the unchanging instructions first and the changing parts last.

## Follow-up questions

In a chat, the second question is often half a question: “How long do I have for that?” The model can look at the conversation. The search engine cannot. It sees one line without a topic.

> [!NOTE]
> **Measured.** 16 pairs of a question and its follow-up. How often was the right clause among the first three?
>
> | Text used for the search | Example | Found |
> |---|---|---:|
> | Follow-up alone | How long do I have for that? | 11&nbsp;of&nbsp;16 |
> | Previous question in front of it | I fell out of student status. Can I get it back? How long do I have for that? | 15&nbsp;of&nbsp;16 |
> | Rewritten so that it stands alone, by hand | What is the deadline to ask for reinstatement of student status? | 15&nbsp;of&nbsp;16 |

Putting the previous question in front costs nothing, and here it was as good as a careful rewrite. It can fail when the user changes the subject, because then the old question disturbs. For that case, let a small language model write the standalone question, and show it to the user: “I searched for: …”.

Carry three things from turn to turn: the last question, the clause that won, and the date. “And in 2023?” keeps the topic and changes only the date.

> [!WARNING]
> **Common mistake.** “Our model has a window of a million tokens, so we send everything.” You pay for every token on every question, the answer gets slower, and the one clause that matters competes with a thousand that do not.

### Check yourself

1. Why does clause 7.1 stay in the smallest budget, while clause 1.3 does not?
2. The budget is full and one more case of 90 tokens does not fit, but a later one of 60 would. What does `assemble` do?
3. When would you accept a summary in a legal system?

<details>
<summary>Answers</summary>

1. The winning clause points to 7.1, so its priority is 1. Clause 1.3 only matched the question and has priority 2 or 3.
2. It skips the first and takes the second, because it tests every unit in order of priority.
3. For orientation, clearly marked as a summary, with a link to the original, and never as the text that is cited.

</details>

---

Previous: [Rules that change: clause lineage](11_rules_that_change.md) · [All chapters](README.md) · Next: [Answers that carry their proof](13_answers_with_proof.md)
