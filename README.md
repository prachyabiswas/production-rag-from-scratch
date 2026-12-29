# Production RAG from scratch



[![tests](https://github.com/prachyabiswas/production-rag-from-scratch/actions/workflows/tests.yml/badge.svg)](https://github.com/prachyabiswas/production-rag-from-scratch/actions/workflows/tests.yml)

Learn to build a RAG system that a real client can use: from “what is an embedding” to evaluation, access control and a server that runs without the internet. 31 chapters, one working system, and a script or a source behind every number.

![The whole system: documents are prepared above, one question is answered below](docs/images/overview.svg)

## Why another RAG repository?

Most tutorials stop when the demo answers its first question. The work that companies pay for begins there: documents that change, clauses that get new numbers, users who may not see everything, answers that must be proved, and a client who asks how you know that it is right.

Here the same questions run through a tutorial pipeline and through the full design, so you can see what each part is worth.

| Design | All needed rules reach the model | Cases shown that apply the right rule |
|---|---:|---:|
| Tutorial RAG, one index | 41% | 36% |
| Full design | 92% | 79% |

Measured on 164 questions with [`scripts/ablation.py`](scripts/ablation.py). [Chapter 16](docs/16_results.md) shows every step in between, with intervals. The documents are invented and small, so these numbers show how the parts work. They do not predict the result on yours.

## The path

| Part | Chapters | At the end you can |
|---|---|---|
| **The problem and the basics** | [0 to 7](docs/README.md#the-problem-and-the-basics) | compute a cosine, a BM25 score and a rank fusion by hand, and say where each search is blind |
| **Build it** | [8 to 13](docs/README.md#build-it) | turn messy PDFs into answers whose every sentence carries a checked quote |
| **Trust it** | [14 to 17](docs/README.md#trust-it) | measure, find the broken stage of a wrong answer, and block a bad release |
| **Ship it** | [18 to 21](docs/README.md#ship-it) | run it, update it without downtime, and calculate what one answer costs |
| **Keep it private** | [22 to 26](docs/README.md#keep-it-private) | run it on one server without the cloud, keep teams apart, and delete a client so that no backup brings the data back |
| **Get the job done, and get the job** | [27 to 30](docs/README.md#get-the-job-done-and-get-the-job) | write a proposal, read a job advertisement, answer 25 interview questions, and build your own project |

New here? Read [Start here](docs/00_start_here.md). It has an eight-week plan. Looking for one word? [RAG from A to Z](docs/92_glossary.md).

## Try it

You need Python 3.11 or newer on Linux or macOS. On Windows, use WSL.

```bash
git clone https://github.com/prachyabiswas/production-rag-from-scratch
cd production-rag-from-scratch
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

**In one minute, without any model.** A lawyer changes sides while the model writes, a client withdraws, and a backup turns out to be useless:

```bash
python scripts/private_demo.py
```

**The whole system.** Three small models, about 220 MB, run on an ordinary processor:

```bash
python scripts/get_models.py
export EMBED_DIR=$PWD/models/minilm RERANK_DIR=$PWD/models/reranker
python scripts/build_index.py
python scripts/train_injection.py
python -m pytest
python scripts/gate.py
```

**Ask a question.**

```bash
export API_TOKEN=choose-one
uvicorn legalrag.api:app --port 8080 &      # wait for "startup complete"
curl -N localhost:8080/ask -H "Authorization: Bearer $API_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"question": "What does clause 5.3 of the Manual say?", "as_of": "2026-12-25"}'
```

Without a language model, the system answers with the first sentence of the best clause, word for word. To get written answers, set `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` to any server that speaks the OpenAI chat format, in the cloud or on your own computer. [`.env.example`](.env.example) lists all settings.

**With containers.** [Chapter 19](docs/19_deployment.md#the-container) starts Milvus as a server, PostgreSQL and the API with Docker, and runs the same release gate against them.

**See the screen.** You need Node.js for this step.

```bash
(cd ui && npm install && npm run build)
python scripts/demo_server.py ui/dist       # then open http://localhost:8011
```

![Screenshot of the answer screen with a marked quote in its source](docs/images/screen.png)

## What is where

| Folder | Content |
|---|---|
| [`docs/`](docs/README.md) | The chapters, problems with solutions, glossary, formulas, checklist |
| [`legalrag/`](legalrag) | The system, one short file per idea |
| [`legalrag/private/`](legalrag/private) | Sizing, walls, keys, audit log, hidden text |
| [`scripts/`](scripts) | Build the index, run the experiments, the release gate, two demos |
| [`tests/`](tests) | Start here when you change something |
| [`db/`](db) | PostgreSQL schema and queries |
| [`solutions/`](solutions) | Solutions to the code problems |
| [`results/`](results) | The raw numbers behind the text |
| [`ui/`](ui) | The React screen |
| [`.github/workflows/`](.github/workflows) | Two automatic checks on a clean machine: tests and gate on every push, and the whole stack in containers |

## If you are looking for a remote job

Start with [what remote jobs ask for](docs/28_what_remote_jobs_ask_for.md): four advertisements from 2026, matched with the chapters and with things that you can show. Then build [a project of your own](docs/30_capstone.md). Please do not present this repository as work for a client. It is a practice project, and [the interview chapter](docs/29_interview.md) explains why saying so helps you.

## What was not tested

- **Written answers of a language model.** Only the search, the checks and the rules were measured. The connection to a model was tested with a stand-in server that checks the format.
- **The GLiNER finder** in `guard.py`. The code follows its public interface, but the model was not run.
- **Speeds on a real graphics card.** Chapter 23 calculates with other people's measurements and says so.

## Related

- [private-legal-ai-hk](https://github.com/prachyabiswas/private-legal-ai-hk): a private assistant for a law firm as a prototype, with a data set of real Hong Kong statutes
- [Agentic-AI-From-Scratch](https://github.com/prachyabiswas/Agentic-AI-From-Scratch): the step before this one

Nothing here is legal advice. The code and the texts are under the [MIT licence](LICENSE).
