from legalrag.plan import research, split_parts


def test_planner_splits_searches_and_stops():
    asked = []

    def search(q):
        asked.append(q); return [{"key": q}]
    question = "How do I apply, and how much does it cost? When does it end?"
    found, log = research(question, search)
    assert log == asked == [question, "How do I apply", "how much does it cost", "When does it end"]
    assert len(research(question, search, plan=lambda q, f: [f"part {len(f)}"], budget=3)[1]) == 3
    assert split_parts("What does clause 5.3 say?") == []
