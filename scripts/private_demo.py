"""One afternoon in a firm that may not use the cloud. No model and no network are needed.

    python scripts/private_demo.py

Amy asks about her client's matter. Edward changes to the other team in the middle of an answer.
Then the client withdraws, and a partner reads the log. Every rule is the real code in legalrag/private."""
import pathlib
import sys
import tempfile
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from legalrag.private.audit import AuditLog, fingerprint
from legalrag.private.keys import Gone, KeyTable, Master
from legalrag.private.walls import Refused, Walls, answer

FILES = {"M-014": {"clause 8.1, page 40": "The Sellers' liability for tax claims ends six years after completion.",
                   "clause 8.2, page 41": "The total liability of the Sellers shall not exceed HK$88,000,000."},
         "M-021": {"paragraph 12, page 5": "The buyer says that the accounts for 2025 were false."},
         "M-050": {"paragraph 3, page 1": "The lease of the warehouse ends on 30 June 2027."}}


class Firm:
    def __init__(self, folder):
        self.keys = KeyTable(folder / "keys.bin", Master())
        self.walls = Walls(team_of={"amy": "deals", "edward": "deals"},
                           owner={"M-014": "deals", "M-021": "disputes", "M-050": "disputes"},
                           conflicts={frozenset(("M-014", "M-021"))})
        self.log = AuditLog(folder / "audit.jsonl", self.keys, secret=b"kept in the key device")
        self.disk = {}
        for matter, clauses in FILES.items():               # nothing readable is ever stored
            self.keys.add(matter)
            self.disk[matter] = {place: self.keys.seal(matter, text.encode()) for place, text in clauses.items()}

    def ask(self, person, matter, question, meanwhile=lambda: None):
        def work():
            clauses = {p: self.keys.unseal(matter, b).decode() for p, b in self.disk[matter].items()}
            asked = set(question.lower().strip("?").split())
            best = max(clauses, key=lambda p: len(asked & set(clauses[p].lower().rstrip(".").split())))
            meanwhile()
            return best, clauses[best]
        try:
            place, text = answer(self.walls, person, matter, work)
        except Refused as no:
            return f"refused: {no}"
        self.log.write(matter, {"who": person, "time": time.strftime("%Y-%m-%dT%H:%M:%S"),
                                "state": f"access list {self.walls.version}",
                                "sources": [{"document": "agreement, signed version", "place": place, "passage": text}]},
                       {"question": question, "answer": text})
        return f"“{text}” ({place})"

    def withdraw(self, matter):
        start = time.perf_counter()
        self.walls.erase(matter)                            # 1. nobody can ask any more
        self.keys.forget(matter)                            # 2. nobody can read any more
        self.disk.pop(matter)                               # 3. the space is given back
        return (time.perf_counter() - start) * 1000


def main(show=print):
    with tempfile.TemporaryDirectory() as folder:
        firm, question = Firm(pathlib.Path(folder)), "What is the total liability of the Sellers?"
        for person in ("amy", "edward"):
            firm.walls.open(person, "M-014")
        show("1. Amy asks:                ", firm.ask("amy", "M-014", question))
        show("2. Edward moves while the model writes:")
        show("   his answer:              ", firm.ask("edward", "M-014", question,
                                                      meanwhile=lambda: firm.walls.move("edward", "disputes")))
        for matter, what in (("M-021", "the opposing side"), ("M-050", "an unrelated matter")):
            try:
                firm.walls.open("edward", matter); show(f"   {what + ':':25s}", "opened")
            except Refused as no:
                show(f"   {what + ':':25s}", f"refused: {no}")
        backup = dict(firm.disk["M-014"])
        show("3. The client withdraws:    ", f"key, index and access gone in {firm.withdraw('M-014'):.0f} ms")
        show("   Amy asks again:          ", firm.ask("amy", "M-014", question))
        try:
            show("   last night's backup:     ", firm.keys.unseal("M-014", backup["clause 8.2, page 41"]))
        except Gone:
            show("   last night's backup:     ", "cannot be read by anybody")
        r = firm.log.read(1)
        show("4. Six months later, the log:", f"{r['who']}, {r['matter']}, {r['sources'][0]['place']}, {r['state']}")
        show("   the words:               ", r["words"] or "erased with the matter")
        same = fingerprint(firm.log.secret, FILES["M-014"]["clause 8.2, page 41"]) == r["sources"][0]["fingerprint"]
        show("   the firm's own paper file:", "is the text that was used" if same else "does not match")
        show("   the chain of records:    ", "complete" if firm.log.first_broken() is None else "BROKEN")


if __name__ == "__main__":
    main()
