"""A log that can prove what was done after the client's words are gone."""
import hashlib
import hmac
import json
import pathlib

from .keys import Gone

START = "0" * 64


def fingerprint(secret, passage):
    """A keyed hash. A plain hash of a short sentence can be found by trying likely sentences."""
    text = " ".join(passage.split())
    return hmac.new(secret, text.encode(), hashlib.sha256).hexdigest()


class AuditLog:
    """Each record has an open part (who, when, which clause, which state of the system) and a
    sealed part (question, answer, passages) under the matter's own key. Each record also carries
    the hash of the one before it, so a changed or missing record breaks the chain."""

    def __init__(self, path, keys, secret):
        self.path, self.keys, self.secret = pathlib.Path(path), keys, secret

    def _records(self):
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines()]

    @staticmethod
    def _hash(record):
        body = {k: v for k, v in record.items() if k != "hash"}
        return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()

    def write(self, matter, open_part, words):
        """`open_part` must hold no client text: codes, versions, places and times only."""
        past = self._records()
        sources = [{k: v for k, v in s.items() if k != "passage"}
                   | {"fingerprint": fingerprint(self.secret, s["passage"])}
                   for s in open_part["sources"]]
        words = words | {"passages": [s["passage"] for s in open_part["sources"]]}
        record = {"n": len(past) + 1, "matter": matter, "open": open_part | {"sources": sources},
                  "sealed": self.keys.seal(matter, json.dumps(words).encode()).hex(),
                  "before": past[-1]["hash"] if past else START}
        record["hash"] = self._hash(record)
        with open(self.path, "a") as f:
            f.write(json.dumps(record) + "\n")
        return record["n"]

    def read(self, n):
        """The open part always. The words only while the matter's key exists."""
        r = self._records()[n - 1]
        try:
            words = json.loads(self.keys.unseal(r["matter"], bytes.fromhex(r["sealed"])))
        except Gone:
            words = None
        return r["open"] | {"matter": r["matter"], "words": words}

    def first_broken(self):
        """Number of the first record that does not fit the chain, or None."""
        before = START
        for i, r in enumerate(self._records(), 1):
            if r["n"] != i or r["before"] != before or r["hash"] != self._hash(r):
                return i
            before = r["hash"]
        return None

    def head(self):
        """Print this once a day and keep it elsewhere: it shows if the END of the log was cut."""
        past = self._records()
        return past[-1]["hash"] if past else START
