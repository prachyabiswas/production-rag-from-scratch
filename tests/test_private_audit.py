import hashlib

import pytest

from legalrag.private.audit import AuditLog, fingerprint
from legalrag.private.keys import KeyTable, Master

PASSAGE = "The total liability of the Sellers shall not exceed HK$88,000,000."


@pytest.fixture()
def log(tmp_path):
    keys = KeyTable(tmp_path / "keys.bin", Master())
    keys.add("M-014")
    log = AuditLog(tmp_path / "audit.jsonl", keys, secret=b"kept in the key device")
    for i in range(3):
        log.write("M-014", {"who": "amy", "time": f"2026-12-25T15:04:1{i}", "state": "release 41, access list 218",
                            "sources": [{"document": "share purchase agreement, draft 3, signed",
                                         "place": "clause 8.2, page 41", "passage": PASSAGE}]},
                  {"question": "What is the cap?", "answer": "HK$88,000,000"})
    return log


def test_before_the_withdrawal_a_partner_reads_everything(log):
    record = log.read(1)
    assert record["words"]["answer"] == "HK$88,000,000" and record["words"]["passages"] == [PASSAGE]


def test_after_the_withdrawal_the_log_still_answers_who_when_and_where(log):
    log.keys.forget("M-014")
    record = log.read(1)
    assert record["words"] is None and "88,000,000" not in log.path.read_text()
    assert (record["who"], record["sources"][0]["place"]) == ("amy", "clause 8.2, page 41")
    assert log.first_broken() is None


def test_the_firms_own_file_can_still_be_compared(log):
    log.keys.forget("M-014")
    kept = log.read(1)["sources"][0]["fingerprint"]
    assert kept == fingerprint(log.secret, PASSAGE.replace(" ", "\n", 3))      # line breaks do not matter
    assert kept != fingerprint(log.secret, PASSAGE.replace("88", "89"))


def test_a_plain_hash_can_be_guessed_and_a_keyed_one_cannot():
    plain = hashlib.sha256(PASSAGE.encode()).hexdigest()
    guesses = [PASSAGE.replace("88", str(n)) for n in range(1, 1000)]
    assert any(hashlib.sha256(g.encode()).hexdigest() == plain for g in guesses)
    keyed = fingerprint(b"a secret", PASSAGE)
    assert not any(fingerprint(b"a guess", g) == keyed for g in guesses)


def test_a_changed_or_missing_record_is_noticed(log):
    lines = log.path.read_text().splitlines()
    log.path.write_text("\n".join([lines[0], lines[1].replace('"amy"', '"ben"'), lines[2]]) + "\n")
    assert log.first_broken() == 2
    log.path.write_text("\n".join([lines[0], lines[2]]) + "\n")
    assert log.first_broken() == 2
    before = AuditLog(log.path, log.keys, log.secret)
    log.path.write_text("\n".join(lines) + "\n"); head = before.head()
    log.path.write_text("\n".join(lines[:2]) + "\n")            # cutting the end leaves a valid chain
    assert before.first_broken() is None and before.head() != head
