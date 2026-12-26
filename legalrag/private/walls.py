"""Who may open which matter. The rules are code, and no prompt can change them."""
from dataclasses import dataclass, field

NO = "No matter with this name is open to you."     # one sentence for every kind of refusal


class Refused(Exception):
    def __init__(self):
        super().__init__(NO)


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


def answer(walls, person, matter, work):
    """Ask the gate twice: before the work, and again before anybody sees the result."""
    if not walls.may_read(person, matter):
        raise Refused
    result = work()
    if not walls.may_read(person, matter):           # something changed while the model was writing
        raise Refused
    return result
