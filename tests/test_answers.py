import http.server
import json
import threading

import pytest

from legalrag.answer import Answer, ChatModel, Claim, build_messages, parse_answer
from legalrag.context import assemble
from legalrag.verify import check, numbers

TODAY = 20261225
QUOTE = "The worker does not have to wait for approval"


@pytest.fixture()
def packed(system):
    r, parents = system
    ev = r("How soon after the transfer is filed can a skilled worker join the new company?", TODAY)
    return assemble(ev, parents, 1500, lambda s: len(s.split()))[0], r.lineage


def good(sources):
    s = next(x for x in sources if x.ref == "2026:5.3")
    return Answer(answerable=True, claims=[Claim(text=QUOTE + ".", sources=[s.sid], quote=QUOTE)])


def test_a_correct_answer_passes(packed):
    sources, lineage = packed
    assert check(good(sources), sources, lineage) == ([], [])


def test_each_kind_of_fabrication_is_caught(packed):
    sources, lineage = packed
    a = good(sources); a.claims[0].sources = ["S99"]
    assert "does not exist" in check(a, sources, lineage)[0][0]
    a = good(sources); a.claims[0].quote = "The worker must always wait for approval"
    assert "quote is not" in check(a, sources, lineage)[0][0]
    a = good(sources); a.claims[0].text = "The worker may start after 45 days."
    assert "45" in check(a, sources, lineage)[0][0]
    case = next(s for s in sources if s.kind == "case")
    a = good(sources); a.claims[0].sources.append(case.sid)
    assert "overruled" in check(a, sources, lineage, {case.ref: "overruled"})[0][0]


def test_the_checker_cannot_see_a_reversed_meaning(packed):
    """This test documents a limit. Chapter 13 says what to do about it."""
    sources, lineage = packed
    a = good(sources); a.claims[0].text = "The worker has to wait for approval."
    assert check(a, sources, lineage)[0] == []


def test_number_words_and_digits_are_the_same():
    assert numbers("within three years") == numbers("within 3 years") == {"3"}


def test_chat_model_speaks_the_openai_format():
    """A stand-in server: it proves the format of the request, not the quality of a model."""
    seen = {}

    class Fake(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            seen["path"], seen["key"] = self.path, self.headers["Authorization"]
            seen["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            answer = json.dumps({"answerable": False, "missing": "the fee of 1999"})
            data = json.dumps({"choices": [{"message": {"content": answer}}]}).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass
    server = http.server.HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    model = ChatModel(f"http://127.0.0.1:{server.server_port}/v1", "secret", "small-model")
    answer, problems = parse_answer(model(build_messages("How much?", [], TODAY)))
    server.shutdown()
    assert answer.missing == "the fee of 1999" and not problems
    assert (seen["path"], seen["key"]) == ("/v1/chat/completions", "Bearer secret")
    assert seen["body"]["model"] == "small-model"
    assert "claims" in seen["body"]["response_format"]["json_schema"]["schema"]["properties"]
