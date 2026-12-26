"""The API and the screen together, on http://localhost:8011. For looking at, not for use.

    python scripts/demo_server.py ui/dist

The question about the transfer approval gets an answer written by hand (it is the picture in
chapter 18). Other questions get the first sentence of the winning clause, or the answer of your own
model if LLM_BASE_URL is set."""
import json
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
os.environ["API_TOKEN"] = "demo"
import uvicorn
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from legalrag import api
from legalrag.answer import QuoteOnly

DIST = pathlib.Path(sys.argv[1])


class ByHand(QuoteOnly):
    """Fills in the source ids of this run. The citation checker then judges it like any answer."""
    def __call__(self, messages):
        if "wait for the transfer approval" not in messages[1]["content"]:
            return super().__call__(messages)
        sid = {s.ref: s.sid for s in self.sources}
        case = next(s for s in self.sources if "two days before the first working day" in s.text)
        claims = [
            ("No. The worker may start as soon as the new employer has filed a non-frivolous petition.",
             sid["2026:5.3"], "The worker does not have to wait for approval"),
            ("The worker must have been admitted lawfully and must not have worked without permission since then.",
             sid["2026:5.3"], "must not have worked without permission since that admission"),
            ("In an earlier case the work was lawful, because the petition had arrived two days before the first working day.",
             case.sid, "The petition had been received two days before the first working day"),
            ("If the petition is denied later, permission to work for the new employer ends on that date.",
             sid["2026:5.4"], "Permission to work for the new employer ends on the date of the denial")]
        return json.dumps({"answerable": True, "missing": "", "claims": [
            {"text": t, "sources": [s], "quote": q} for t, s, q in claims]})


pipe = api.build_pipeline()
if isinstance(pipe.llm, QuoteOnly):
    pipe.llm = ByHand()
api.app.state.pipeline = pipe


@api.app.get("/", response_class=HTMLResponse)
def page():
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            '<title>Legal research assistant</title><link rel="stylesheet" href="/static/app.css"><div id="root"></div>'
            '<script>window.API_TOKEN="demo"</script><script src="/static/app.js"></script></html>')


api.app.mount("/static", StaticFiles(directory=DIST))
uvicorn.run(api.app, port=8011, log_level="warning")
