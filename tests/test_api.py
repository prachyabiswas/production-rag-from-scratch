import json

from legalrag.answer import QuoteOnly
from legalrag.guard import Cascade
from legalrag.pipeline import Pipeline


def test_the_endpoint_streams_and_refuses_strangers(system, monkeypatch):
    from fastapi.testclient import TestClient

    from legalrag.api import app
    monkeypatch.setenv("API_TOKEN", "t0ken")
    r, parents = system
    app.state.pipeline = Pipeline(r, parents, QuoteOnly(), lambda s: len(s.split()),
                                  guard=Cascade(classifier=lambda text: 0.0))
    with TestClient(app) as http:
        body = {"question": "What does clause 5.3 of the Manual say?", "as_of": "2026-12-25"}
        assert http.post("/ask", json=body).status_code == 401
        assert http.post("/ask", json=body | {"question": "x" * 2001},
                         headers={"Authorization": "Bearer t0ken"}).status_code == 422
        r = http.post("/ask", json=body, headers={"Authorization": "Bearer t0ken"})
    assert r.status_code == 200 and r.text.count("event: stage") == 3
    last = json.loads(r.text.strip().split("data: ")[-1])
    assert last["status"] == "answered" and last["claims"][0]["sources"] == ["S3"]
    assert "audit" not in last                                       # scores stay on the server
