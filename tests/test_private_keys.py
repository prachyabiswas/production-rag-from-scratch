import shutil
import time

import pytest

from legalrag.private.keys import Gone, KeyTable, Master


@pytest.fixture()
def table(tmp_path):
    keys = KeyTable(tmp_path / "keys.bin", Master())
    for matter in ("M-014", "M-021"):
        keys.add(matter)
    return keys


def test_only_the_forgotten_matter_is_lost(table):
    a, b = table.seal("M-014", b"the cap is 88 million"), table.seal("M-021", b"other client")
    table.forget("M-014")
    with pytest.raises(Gone):
        table.unseal("M-014", a)
    assert table.unseal("M-021", b) == b"other client"


def test_a_backup_of_the_key_table_does_not_bring_it_back(table, tmp_path):
    secret = table.seal("M-014", b"the cap is 88 million")
    shutil.copy(table.path, tmp_path / "backup.bin")
    table.forget("M-014")
    shutil.copy(tmp_path / "backup.bin", table.path)            # somebody restores last night
    with pytest.raises(Gone):
        table.unseal("M-014", secret)


def test_a_crash_in_the_middle_loses_no_other_matter(table, monkeypatch):
    b = table.seal("M-021", b"other client")
    monkeypatch.setattr(table.master, "keep_only", lambda slot: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        table.forget("M-014")
    monkeypatch.undo()
    again = KeyTable(table.path, table.master)                  # the start-up finishes the job
    assert again.unseal("M-021", b) == b"other client" and len(table.master._slots) == 1


def test_a_file_cannot_be_passed_off_as_another_matter(table):
    with pytest.raises(Gone):
        table.unseal("M-021", table.seal("M-014", b"the cap is 88 million"))


def test_forgetting_is_fast_with_thousands_of_matters(tmp_path):
    keys = KeyTable(tmp_path / "keys.bin", Master())
    keys._write({f"M-{i:04d}": "00" * 32 for i in range(3000)}, keys.path.read_bytes()[0])
    start = time.perf_counter()
    keys.forget("M-1234")
    assert time.perf_counter() - start < 2 and len(keys._read()) == 2999
