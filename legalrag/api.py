"""HTTP layer: one endpoint that streams progress, then the checked answer."""
import hmac
import json
import os
from contextlib import asynccontextmanager
from dataclasses import asdict
from datetime import date

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field


class Ask(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    as_of: date | None = None


def build_pipeline():
    from .answer import ChatModel, QuoteOnly
    from .embed import Embedder, Reranker
    from .guard import Cascade, OnnxClassifier
    from .lineage import Lineage
    from .pipeline import Pipeline
    from .retrieve import Retriever
    from .store import Store
    store = Store(os.getenv("MILVUS_URI", "data/legal.db"))
    lineage = Lineage(json.load(open("data/lineage.json")))
    retriever = Retriever(store, Embedder(), Reranker(), lineage)
    llm = ChatModel() if os.getenv("LLM_BASE_URL") else QuoteOnly()
    versions = {"prompt": "3", "model": os.getenv("LLM_MODEL", "quote-only"),
                "index": os.getenv("INDEX_VERSION", "v7")}
    return Pipeline(retriever, json.load(open("data/parents.json")), llm,
                    count=lambda s: int(len(s.split()) * 1.4),    # better: your tokenizer
                    guard=Cascade(OnnxClassifier()), versions=versions,
                    log=lambda record: print(json.dumps(record)))


def user(authorization: str = Header(default="")):
    """Replace with real sign-in (OIDC). It fails closed: no token, no answer."""
    token = os.getenv("API_TOKEN")
    if not token or not hmac.compare_digest(authorization.encode(),
                                            f"Bearer {token}".encode()):
        raise HTTPException(401, "Sign in first")
    return "demo-user"


@asynccontextmanager
async def lifespan(app):
    app.state.pipeline = getattr(app.state, "pipeline", None) or build_pipeline()
    yield

app = FastAPI(title="Legal research assistant", lifespan=lifespan)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/ask")
def ask(body: Ask, who: str = Depends(user)):
    day = int((body.as_of or date.today()).strftime("%Y%m%d"))

    def events():
        for kind, item in app.state.pipeline.stream(body.question, day):
            data = item if kind == "stage" else asdict(item)
            if kind == "result":
                data.pop("audit")             # scores and versions stay on the server
            yield f"event: {kind}\ndata: {json.dumps(data)}\n\n"
    return StreamingResponse(events(), media_type="text/event-stream")
