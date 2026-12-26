from legalrag import corpus

TODAY = 20261225


def test_every_clause_number_can_be_looked_up(system):
    r, _ = system
    for c in corpus.clauses(2026):
        assert r.find_laws(f"What does clause {c['clause']} say?", TODAY)[0]["key"] == f"2026:{c['clause']}"


def test_only_law_in_force_is_returned(system):
    r, _ = system
    assert {x["edition"] for x in r.find_laws("How much does Form N-210 cost?", TODAY)} == {2026}
    assert {x["edition"] for x in r.find_laws("How much does Form N-210 cost?", 20210315)} == {2020}


def test_linked_cases_cite_the_rule_under_some_number(system):
    r, _ = system
    ev = r("How soon after the transfer is filed can a skilled worker join the new company?", TODAY)
    keys = r.lineage.history(ev.laws[0]["key"])
    assert ev.linked and all(set(c["refs"]) & keys for c in ev.linked)


def test_no_case_from_the_future(system):
    r, _ = system
    ev = r("When may a W-1 worker start with a new employer?", 20220101)
    assert all(c["decided"] <= 20220101 for c in ev.linked + ev.related)
