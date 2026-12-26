# 24. Walls between teams and clients

*The right to read is decided by code, before the search, and again before the answer is shown.*

**After this chapter you can**

- write access rules that survive a change of team and a conflict found later
- refuse without telling the person what you are hiding
- name the two places where such a rule must never stand

## Three rules that sound easy

1. A lawyer may open the matters of his or her own team.
2. A lawyer who changes team loses the old matters at once.
3. Nobody may work on both sides of a conflict.

Most systems get the first two right with a table of roles. The third one fails quietly, because it is not about today. It is about everything that a person has ever read.

## The case that breaks a role table

Edward works in the deals team on M-014, the purchase of a company. A year later the buyer sues the seller. That is M-021, and the disputes team works for the other side. Then Edward changes to the disputes team.

![What one lawyer may open, before and after a change of team](images/wall.svg)

*Roles alone would open M-021 to Edward on his first day in the new team.*

A role table says: Edward is in disputes, M-021 belongs to disputes, so open it. The table is correct, and the firm has just broken its duty to a client. What stops it is a list that never forgets: **the matters that Edward has ever opened.**

[`legalrag/private/walls.py`](../legalrag/private/walls.py): `seen` is the important line. It is written when a matter is opened, and nothing removes it, not even the erasure of the matter.

<!-- from: legalrag/private/walls.py -->
```python
@dataclass
class Walls:
    team_of: dict                                    # person -> team
    owner: dict                                      # matter -> team
    conflicts: set = field(default_factory=set)      # {frozenset({"M-014", "M-021"}), ...}
    seen: dict = field(default_factory=dict)         # person -> every matter ever opened
    open_now: dict = field(default_factory=dict)     # person -> matters open today
    erased: set = field(default_factory=set)
    version: int = 0                                 # grows with every change, for the audit log

    def _blocked(self, person, matter):
        """Has this person ever worked on a matter that conflicts with this one?"""
        return any(frozenset((matter, old)) in self.conflicts for old in self.seen.get(person, ()))

    def may_read(self, person, matter):
        return (matter in self.owner and matter not in self.erased
                and self.team_of.get(person) == self.owner[matter]
                and matter in self.open_now.get(person, ())
                and not self._blocked(person, matter))

    def open(self, person, matter):
        """Give access to one matter, or refuse without saying why."""
        allowed = (matter in self.owner and matter not in self.erased
                   and self.team_of.get(person) == self.owner[matter]
                   and not self._blocked(person, matter))
        if not allowed:
            raise Refused
        self.open_now.setdefault(person, set()).add(matter)
        self.seen.setdefault(person, set()).add(matter)
        self.version += 1

    def move(self, person, new_team):
        """The person loses every open matter at once. What was seen stays on record."""
        self.team_of[person], self.open_now[person] = new_team, set()
        self.version += 1

    def leave(self, person):
        self.team_of.pop(person, None); self.open_now.pop(person, None)
        self.version += 1

    def add_conflict(self, a, b):
        """Two clients can become opponents years later. Nobody who saw one keeps the other."""
        self.conflicts.add(frozenset((a, b)))
        self.version += 1

    def erase(self, matter):
        """The client withdraws. `seen` still holds the name: the wall must outlive the files."""
        self.erased.add(matter)
        for matters in self.open_now.values():
            matters.discard(matter)
        self.version += 1
```

Read `_blocked` once more. It covers two directions. A new matter is refused because of an old one. And an open matter closes because a conflict was recorded later, which happens when two clients become opponents years after the work began.

## One sentence for every refusal

What does the system say when Edward asks for M-021? If it says “You may not open this matter because of a conflict”, he has learned that the matter exists and that it concerns his old client. If it says “No such matter” for unknown names and “No permission” for real ones, he can find out all names by trying.

So there is exactly one sentence, and a test compares the three cases letter by letter:

```python
NO = "No matter with this name is open to you."     # one sentence for every kind of refusal
```

The same thought applies to numbers. A search that says “12 results, 3 of them hidden” has already said too much. So does a list of recent questions, and an answer that arrives faster because somebody asked before ([chapter 23](23_model_and_gpu.md)).

## Ask the gate twice

A local model needs 15 to 30 seconds for an answer. In this time the world can change: HR moves a lawyer, a client withdraws. A check at the start is not enough.

[`legalrag/private/walls.py`](../legalrag/private/walls.py): The second question is as cheap as the first one. If the right is gone, the finished answer is thrown away.

<!-- from: legalrag/private/walls.py -->
```python
def answer(walls, person, matter, work):
    """Ask the gate twice: before the work, and again before anybody sees the result."""
    if not walls.may_read(person, matter):
        raise Refused
    result = work()
    if not walls.may_read(person, matter):           # something changed while the model was writing
        raise Refused
    return result
```

The test `test_an_unfinished_answer_is_withheld` moves the lawyer while the model is “writing”. Without the second check the answer would still appear on the screen.

## Where the wall must not stand

**Not in the prompt.** “Do not mention matter M-021” means that the text of M-021 is already in the model's hands. A clever question gets it out.

**Not on the screen.** Hiding results that the server has already sent is decoration. Anyone can open the developer tools of the browser.

The wall stands in the server, before the search, with the identity from the sign-in and never from the text of the question. In this design there is one more wall behind it: the matter's files are sealed, and without the gate's permission nobody asks for the key ([chapter 25](25_deletion_you_can_prove.md)).

## Five questions for the client

- Who decides that two matters conflict, and how fast does the system learn it?
- When a person moves, which system knows it first? Can it push the change to us?
- May a partner see matters of several teams? Then who approves it, and for how long?
- Is a wall inside one firm enough for these two clients at all? That is a legal question, and the firm's risk partner answers it.
- Who reads the list of refused attempts, and how often?

> [!WARNING]
> **Common mistake.** Testing only what people may do. Write a test for every “may not”: the wrong team, the old team, the opposing side, an unknown name, a matter that was erased, a person who left. Seven of these tests are in `tests/test_private_walls.py`, and they run in a fraction of a second.

### Check yourself

1. Why is the access history kept after the matter itself was erased?
2. Two clients become opponents today. Amy works on both. What does the program do, and what must a person do?
3. Someone proposes: “We filter the results by team after the search. It is simpler.” What is wrong?

<details>
<summary>Answers</summary>

1. The conflict lives in the lawyer's head, not in the files. Without the history, the new matter on the other side would open.
2. The program closes both for her. A person decides who takes over each of them.
3. Text of other teams has already been loaded, ranked and possibly logged. One forgotten filter shows it. Filter before the search.

</details>

---

Previous: [Choosing the model and the graphics card](23_model_and_gpu.md) · [All chapters](README.md) · Next: [Deletion that you can prove](25_deletion_you_can_prove.md)
