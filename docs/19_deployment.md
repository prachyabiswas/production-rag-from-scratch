# 19. Deployment

*Put every part where it can fail alone, and make every change reversible.*

**After this chapter you can**

- draw a deployment and explain every box
- replace an index without a second of downtime
- adapt the same design to a client who forbids the cloud

The drawing uses the names of one cloud, because names make a design concrete. Every large provider has the same boxes under other names.

![A reference deployment on AWS](images/aws.svg)

*Users reach two public addresses. Everything that holds data sits in a private network.*

| Box | Job | Why this choice | Alternative |
|---|---|---|---|
| CloudFront and S3 | Deliver the React files | No server to maintain | Any static host |
| Load balancer with WAF | Encryption, basic attack filter | One entrance to protect | API Gateway |
| ECS Fargate | Runs the API container | No machines to patch | EKS if the client already uses Kubernetes |
| RDS PostgreSQL | System of record | Backups and failover included | Aurora |
| Milvus | Search index | Vectors and keywords in one engine | A managed Milvus, or pgvector for small data |
| SQS and a worker | Ingestion away from user traffic | A large upload never slows a question | Step Functions |
| Secrets Manager, KMS | Keys and encryption | No password in code or image | Vault |
| CloudWatch and traces | See what happens | Alarms at night | Grafana stack |

For a few hundred thousand chunks, ask whether you need Milvus at all. PostgreSQL with the pgvector extension keeps texts, vectors and lineage in one database, and one database is easier to run than two. Milvus pays off with millions of vectors and with keyword search in the same engine.

## The container

[`Dockerfile`](../Dockerfile): No compiler, no root user, and the models are inside.

<!-- from: Dockerfile -->
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt
COPY legalrag ./legalrag
COPY data/injection.onnx data/parents.json data/lineage.json ./data/
COPY models ./models
ENV EMBED_DIR=/app/models/minilm RERANK_DIR=/app/models/reranker
RUN useradd --system --no-create-home app
USER app
EXPOSE 8000
HEALTHCHECK --interval=15s --start-period=60s CMD python -c \
  "import urllib.request as u; u.urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "legalrag.api:app", "--host", "0.0.0.0", "--port", "8000"]
```

Two habits prevent most incidents. **Pin every version**, because a new release of a search library can change results without an error. And **ship the models inside the image** or from your own storage. A container that downloads its model at start-up does not start on the day when the model site is down.

A local copy of production, with Milvus, PostgreSQL and the API, is described in [`compose.yaml`](../compose.yaml). Get the models, build the index and train the guard first, as the [README](../README.md#try-it) shows. Then:

```bash
cp .env.example .env                    # choose a token and a password
docker compose up --build --wait        # returns when all three are healthy
export MILVUS_URI=http://localhost:19530
python scripts/build_index.py           # the server starts empty, so fill it
python scripts/gate.py                  # the same questions, now against the server
```

> [!NOTE]
> **Measured.** The release gate gave the same numbers with a file on one computer and with the Milvus server in its container: law completeness 92%, case precision 79%.

PostgreSQL starts with the empty tables of `db/schema.sql`. Filling them is a good exercise, and `scripts/check_sql.py` shows every insert.

> [!WARNING]
> **Common mistake.** “We read the file, and it looks right.” The first version of this one had been read, and it did not start: one of its images had disappeared from the public registry. Two more faults waited behind that one. The API did not wait until the database was ready, and no script could fill the server. Now the workflow [`stack.yml`](../.github/workflows/stack.yml) starts everything on a clean machine and asks a question.

## Replace the index without downtime

New clauses, a new chunker and a new embedding model all need a new index. Never rebuild the one that users are searching.

![Rebuild beside the live index, then move the alias](images/blue_green.svg)

*In production the API asks for `laws_live`. Only the meaning of this name changes.*

[`legalrag/store.py`](../legalrag/store.py): One call moves the live name. A test proves that searches follow it.

<!-- from: legalrag/store.py -->
```python
class Store:  # shown in part
    def publish(self, alias, collection):
        """Point a live name at a new collection in one step. The old one stays."""
        move = (self.db.alter_alias if self.db.has_collection(alias)
                else self.db.create_alias)
        move(collection_name=collection, alias=alias)
```

1. Build `laws_v8` next to `laws_v7`.
2. Run the golden set against `laws_v8`. The gate from [chapter 15](15_evaluation.md) decides.
3. Move the alias. Running searches finish on the old index, new ones use the new index.
4. Keep `laws_v7` for a week. Going back is one more call.

If laws and cases must change together, for example because of a new embedding model, build both and move both aliases, laws first. For a moment they do not match, so do it when nobody works, or give the API one configuration value that names both.

## Security checklist

- No database has a public address. The API reaches the model through a private link where the provider offers one.
- Every user signs in through the firm's own directory. The API reads role and matters from the signed token.
- All storage is encrypted. Backups are encrypted and a restore has been tested.
- The audit log can be written and read, but not changed, by the application.
- Logs contain placeholders, never names ([chapter 14](14_guardrails.md)).
- The provider's contract forbids training on your data and states how long requests are kept.
- One engineer can deploy, another must approve.

## When the client says “no cloud”

Some firms do not allow any document or question to leave the building. The design survives. Only the boxes change. This is the short version, and [chapters 22 to 26](22_private_on_premise.md) build it.

| Cloud version | On the firm's own server |
|---|---|
| Hosted model | An open-weight model behind vLLM or Ollama. `ChatModel` in this project speaks the same protocol |
| ECS, RDS, managed services | Docker Compose or Kubernetes on one or two servers |
| CloudFront | A web server inside the office network |
| Provider's safety layer | Your own guard models |
| Elastic capacity | A fixed number of users at the same time. Measure it before you promise it |
| Automatic updates | A signed package, brought in and checked by hand |

The quality of a smaller local model is the open question. This is where the citation checker pays for itself: you can measure how often each model passes, and choose with data.

### Check yourself

1. Why does ingestion run in a separate worker?
2. The golden set fails on `laws_v8`. What do users notice?
3. The client has 40,000 chunks and one administrator. Milvus or pgvector?

<details>
<summary>Answers</summary>

1. Parsing and embedding use much processor time and would slow down questions.
2. Nothing. The alias still points to `laws_v7`.
3. Most likely pgvector. An exact search over 40,000 vectors is fast, and one database is easier for one person.

</details>

---

Previous: [The API and the screen](18_api_and_screen.md) · [All chapters](README.md) · Next: [Running it: updates, audit, cost](20_operations.md)
