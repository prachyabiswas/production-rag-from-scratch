# 25. Deletion that you can prove

*Deleting a file is easy. Deleting every copy, including the one on last night's backup, needs a different idea.*

**After this chapter you can**

- delete a client everywhere by destroying one key
- write a log that proves what happened and contains nothing that had to be deleted
- say in one sentence what a deletion certificate rests on

## Where one document hides

Count the copies of a single contract in a running system: the original, the text, the chunks, the vectors, the keyword index, the cached prompt, the chat history, the style notes that somebody wrote after reading it, last night's backup, and the backup of the month before. A program that deletes them one by one will miss one. And nobody can write into a backup disk that lies in a safe.

## Destroy the key instead

Seal everything that belongs to one matter with one key. Never store a readable copy. Then all copies, wherever they are, depend on 32 bytes. Destroy these bytes, and every copy becomes noise at the same moment. This is called cryptographic erasure, and it is an accepted way to erase storage under conditions ([NIST, questions and answers on SP 800-88r2](https://csrc.nist.gov/files/pubs/sp/800/88/r2/final/docs/sp800-88r2-faq.pdf)). The most important ones: the encryption is sound, no readable copy was ever stored, and every copy of the key is destroyed.

![Forgetting one client by destroying one key](images/forget.svg)

*One small table holds all matter keys. The table itself is sealed by a master key.*

There is one trap in this picture. The key table is in the backup too. If you only delete a line and save the table, last night's copy still has the key. So the withdrawal does three things in this order: write a new table without the key, seal it with a **new** master key, and destroy the old master key. From that moment the old table opens for nobody.

[`legalrag/private/keys.py`](../legalrag/private/keys.py): The order matters. A crash before the last line loses nothing, and the next start finishes the job.

<!-- from: legalrag/private/keys.py -->
```python
class KeyTable:  # shown in part
    def add(self, matter):
        table = self._read()
        table.setdefault(matter, AESGCM.generate_key(256).hex())
        self._write(table, self.path.read_bytes()[0])

    def _write(self, table, slot):
        """Write beside the old file, force it to the disk, then swap the names in one step."""
        new = self.path.with_suffix(".new")
        with open(new, "wb") as f:
            f.write(self.master.seal(slot, json.dumps(table).encode()))
            f.flush(); os.fsync(f.fileno())
        os.replace(new, self.path)

    def forget(self, matter):
        """New table without this key, under a NEW master key. Then the old master key is destroyed,
        so an old copy of the table, on a backup for example, opens for nobody."""
        table = self._read()
        table.pop(matter, None)
        slot = self.master.new_slot()
        self._write(table, slot)                                # a crash here loses nothing
        self.master.keep_only(slot)
```

| Question | Answer |
|---|---|
| Why not one key per matter inside a key device? | A small device holds at most 256 objects ([device specification](https://docs.yubico.com/hardware/yubihsm-2/hsm-2-user-guide/hsm2-device-specs.html)). A firm has thousands of matters. So the device keeps the master key, and the table keeps the rest |
| What if the power fails in the middle? | The new table is written beside the old one, forced to the disk, and then swapped in one step. A test cuts the program at the worst moment |
| What about the other matters? | Their keys are carried on into the new table. They notice nothing |
| Can a file of one client be passed off as another's? | No. The name of the matter is part of the seal, and a file under the wrong name does not open |

> [!NOTE]
> **Measured.** A table with 3,000 matters is rewritten in a few milliseconds. In practice the withdrawal takes minutes, because running jobs must stop and the model must be restarted.

## The log must prove, and it must forget

Requirement 4 says: half a year later, a partner can still see who asked what. Requirement 2 says: nothing of the client may be left. One record has to satisfy both, so it has two parts.

| Open part, stays | Sealed part, goes with the key |
|---|---|
| Who asked, and when | The question |
| Matter code, document type, version, clause, page | The answer |
| Versions of model, prompt, law library and access list | The passages that were read |
| A keyed fingerprint of every passage | |

[`legalrag/private/audit.py`](../legalrag/private/audit.py): The open part must hold no client text. `read` returns the words only while the key exists.

<!-- from: legalrag/private/audit.py -->
```python
class AuditLog:  # shown in part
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
```

**The fingerprint** is the clever piece. The firm keeps its own file for years, because professional rules usually demand it. If somebody asks later “was this really the clause that the system used?”, the partner takes that file, computes the fingerprint, and compares.

It has to be a **keyed** hash. A plain hash of a short sentence can be guessed: write the sentence with every amount from 1 to 999 million, hash them all, and compare.

**From the tests: the plain hash falls, the keyed one does not**

```python
plain = hashlib.sha256(PASSAGE.encode()).hexdigest()
guesses = [PASSAGE.replace("88", str(n)) for n in range(1, 1000)]
assert any(hashlib.sha256(g.encode()).hexdigest() == plain for g in guesses)
```

**The chain.** Every record contains the hash of the one before it. Change one word in the middle, and all later records stop fitting.

[`legalrag/private/audit.py`](../legalrag/private/audit.py): The chain finds a changed or a missing record. It cannot see that the last records were cut off, so `head` is noted elsewhere once a day.

<!-- from: legalrag/private/audit.py -->
```python
class AuditLog:  # shown in part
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
```

## The certificate

When a client asks for proof, do not write “we have deleted your data”. Write what was done and what was tested.

1. The gate closed at 14:02:05. No question on this matter was accepted afterwards.
2. All jobs of this matter ended at 14:03. The model was restarted.
3. The new key table was written at 14:04, and the old master key was destroyed.
4. The files were deleted on the server and on the backup unit at 14:07.
5. **Test:** the search finds nothing, last night's backup cannot be opened, and the style notes are identical to notes that were built without ever reading this matter.
6. What remains: the open part of the log, and the firm's own file, which the firm must keep.

Point 6 is the honest one. Say it before the client finds out.

> [!NOTE]
> Whether the short record may stay after a withdrawal is a legal question with different answers in different places. Bring it to the firm's risk partner before you build, together with an example record, so that the discussion is about something concrete.

### Check yourself

1. Why is a new master key needed, and not only a new table?
2. Name two places where a readable copy could survive the destruction of the key.
3. A partner wants the full question to stay in the log for ever. What do you answer?

<details>
<summary>Answers</summary>

1. The backup holds the old table, and the old master key would still open it.
2. A temporary file from OCR, a swap partition, a debug log with full prompts, a printed page.
3. The question contains client facts, so it falls under the withdrawal. The open part still answers who, when, which clause and which version.

</details>

---

Previous: [Walls between teams and clients](24_walls_between_teams.md) · [All chapters](README.md) · Next: [Documents that lie](26_hostile_documents.md)
