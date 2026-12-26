from legalrag import chunk, corpus, parse


def test_long_clause_is_cut_at_sentence_ends():
    text = " ".join(f"Sentence number {i} has exactly seven words." for i in range(60))
    parts = chunk.split_long(text, 100)
    assert " ".join(parts) == text
    assert all(p.endswith(".") and len(p.split()) <= 100 for p in parts)


def test_every_child_knows_its_parent_and_its_edition(tmp_path):
    corpus.write_manual_pdf(2026, tmp_path / "m.pdf")
    clauses, _ = parse.parse_manual(tmp_path / "m.pdf")
    parents, children = chunk.build_law_chunks(clauses, 2026, 20260101, 99991231)
    for c in children:
        assert c["clause"] in [x["number"] for x in parents[c["parent_id"]]["clauses"]]
        assert c["key"] == f"2026:{c['clause']}" and c["text"].startswith("Migration Manual > Section ")


def test_a_case_stores_the_edition_together_with_the_number():
    case = {"case_id": "C1", "name": "X", "decided": "2020-06-01", "outcome": "allowed", "text": "Under clause 5.1 ..."}
    assert chunk.build_case_chunks([case], corpus.edition_on)[0]["refs"] == ["2020:5.1"]


def test_windows_overlap():
    text = " ".join(map(str, range(250)))
    windows = chunk.fixed_chunks(text, 100, 20)
    assert windows[0].split()[-20:] == windows[1].split()[:20]
