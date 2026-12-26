# 92. RAG from A to Z

*Every technical word of these chapters in one or two plain sentences, and the chapter that explains it.*

[A](#a) · [B](#b) · [C](#c) · [D](#d) · [E](#e) · [F](#f) · [G](#g) · [H](#h) · [I](#i) · [K](#k) · [L](#l) · [M](#m) · [N](#n) · [O](#o) · [P](#p) · [Q](#q) · [R](#r) · [S](#s) · [T](#t) · [V](#v)

## A

| Word | Meaning | Chapter |
|---|---|---:|
| **Ablation** | An experiment that adds or removes one part at a time, to see what each part is worth | [16](16_results.md) |
| **Access history** | The list of every matter that a person has ever opened. It keeps conflicts closed after a change of team | [24](24_walls_between_teams.md) |
| **Agent** | A program in which a language model chooses the next step | [21](21_build_buy_or_agent.md) |
| **Alias** | A second name for a collection. It can be moved to a new collection in one step | [19](19_deployment.md) |
| **ANN** | Approximate nearest neighbour search. Fast, and sometimes misses a result | [6](06_vector_indexes.md) |
| **As-of date** | The day for which the user wants to know the law | [11](11_rules_that_change.md) |
| **Audit record** | Everything needed to rebuild one answer later: sources, versions, checks, times | [20](20_operations.md) |
| **Authority** | How much weight a legal source has, for example binding or persuasive | [1](01_the_problem.md) |

## B

| Word | Meaning | Chapter |
|---|---|---:|
| **Bi-encoder** | An embedding model. It turns question and text into vectors separately | [4](04_embeddings.md) |
| **BM25** | A formula that ranks texts by shared words. Rare words count more | [5](05_keyword_search.md) |
| **Bootstrap** | A way to get an interval by drawing new samples from your own data many times | [15](15_evaluation.md) |
| **Breadcrumb** | The path of titles in front of a chunk, such as manual, section, clause | [4](04_embeddings.md) |

## C

| Word | Meaning | Chapter |
|---|---|---:|
| **Cascade** | Several checks in a row, cheap ones first. Only unsure cases move on | [14](14_guardrails.md) |
| **Chunk** | The unit of text that is stored and found | [9](09_chunking.md) |
| **Citator** | A service that tells whether a decision is still good law | [11](11_rules_that_change.md) |
| **Cohen's kappa** | Agreement of two graders after chance has been removed. 1 is perfect, 0 is chance | [15](15_evaluation.md) |
| **Context engineering** | Deciding exactly what the model reads, in which order and with which labels | [12](12_context_budget.md) |
| **Context window** | The largest number of tokens that a model can handle at once | [3](03_rag_from_first_principles.md) |
| **Cosine similarity** | The angle between two vectors as a number from −1 to 1 | [4](04_embeddings.md) |
| **Cross-encoder** | A model that reads question and text together and gives one score. Used as reranker | [7](07_fusion_and_reranking.md) |
| **Crowding** | One kind of document fills all places of the result list | [2](02_why_simple_rag_fails.md) |
| **Cryptographic erasure** | Deleting data by destroying the key that is needed to read it. Works for every copy, also on backups | [25](25_deletion_you_can_prove.md) |

## D

| Word | Meaning | Chapter |
|---|---|---:|
| **Dense vector** | A list of numbers in which almost every entry is used. It describes the topic | [4](04_embeddings.md) |

## E

| Word | Meaning | Chapter |
|---|---|---:|
| **Edition** | One version of the law, valid from one date to another | [11](11_rules_that_change.md) |
| **Embedding** | The dense vector that a model computes for a text | [4](04_embeddings.md) |
| **Ethical wall** | A barrier inside one firm between people who work for opposing clients | [24](24_walls_between_teams.md) |
| **Exact search** | Compares the question with every vector. Slow for millions, never wrong | [6](06_vector_indexes.md) |

## F

| Word | Meaning | Chapter |
|---|---|---:|
| **Fail closed** | If a check cannot decide, the answer is no | [14](14_guardrails.md) |
| **Fingerprint** | A short code computed from a text with a secret key. It proves later that two texts are the same, without showing them | [25](25_deletion_you_can_prove.md) |

## G

| Word | Meaning | Chapter |
|---|---|---:|
| **Golden set** | Questions with answer keys that an expert has approved | [15](15_evaluation.md) |
| **Grounded** | Every statement is supported by the retrieved text | [3](03_rag_from_first_principles.md) |
| **Guardrail** | A check on what goes into the model or comes out of it | [14](14_guardrails.md) |

## H

| Word | Meaning | Chapter |
|---|---|---:|
| **Hallucination** | A statement that is false or not supported by the sources | [3](03_rag_from_first_principles.md) |
| **Hash chain** | Each record contains the hash of the one before it, so a changed record in the middle is noticed | [25](25_deletion_you_can_prove.md) |
| **Hidden text** | Text that a parser reads and a person cannot see, for example white letters on white paper | [26](26_hostile_documents.md) |
| **HNSW** | An index in the form of a layered graph. The usual choice for vector search | [6](06_vector_indexes.md) |
| **Hybrid search** | Dense search and keyword search together | [7](07_fusion_and_reranking.md) |

## I

| Word | Meaning | Chapter |
|---|---|---:|
| **Idempotent** | A second run changes nothing | [8](08_from_documents_to_data.md) |
| **Indirect injection** | An order to the model that is hidden in a document | [14](14_guardrails.md) |

## K

| Word | Meaning | Chapter |
|---|---|---:|
| **KV cache** | The memory that a model keeps for each token it has read. It limits how many people one card can serve | [23](23_model_and_gpu.md) |

## L

| Word | Meaning | Chapter |
|---|---|---:|
| **Lineage** | The record of how a rule moved from number to number through the editions | [11](11_rules_that_change.md) |
| **LLM judge** | A language model that grades an answer or decides a hard case | [13](13_answers_with_proof.md) |

## M

| Word | Meaning | Chapter |
|---|---|---:|
| **Master key** | The key that seals the table of all other keys. It lives in a separate device | [25](25_deletion_you_can_prove.md) |
| **MCP** | Model Context Protocol, a common plug between models and tools or data | [21](21_build_buy_or_agent.md) |
| **MMR** | Maximal marginal relevance. Chooses results that are relevant and different from each other | [7](07_fusion_and_reranking.md) |
| **MRR** | The average of one divided by the place of the first right result | [15](15_evaluation.md) |

## N

| Word | Meaning | Chapter |
|---|---|---:|
| **nDCG** | Quality of a ranking, where right results at the top count more. 1 is perfect | [15](15_evaluation.md) |

## O

| Word | Meaning | Chapter |
|---|---|---:|
| **OCR** | Optical character recognition. A program guesses the letters in the picture of a page | [8](08_from_documents_to_data.md) |
| **ONNX** | A file format for trained models that runs without the training library | [14](14_guardrails.md) |
| **On-premise** | On machines in the client's own rooms, without the cloud | [22](22_private_on_premise.md) |

## P

| Word | Meaning | Chapter |
|---|---|---:|
| **Parent and child** | The child is small and is searched. The parent is large and is read | [9](09_chunking.md) |
| **PII** | Personally identifiable information, such as names, numbers and addresses | [14](14_guardrails.md) |
| **Placeholder** | A neutral mark such as `[PERSON_1]` that stands for personal data | [14](14_guardrails.md) |
| **Precision@k** | The share of the first k results that are right | [15](15_evaluation.md) |
| **Prefix cache** | A server keeps the beginning of earlier prompts to save time. Between clients it must be switched off or separated | [23](23_model_and_gpu.md) |
| **Prompt injection** | Text that tries to take control of the model | [14](14_guardrails.md) |
| **Pruning** | Leaving out the least important units until the context fits | [12](12_context_budget.md) |

## Q

| Word | Meaning | Chapter |
|---|---|---:|
| **Quantisation** | Storing the numbers of a model in fewer bits. Saves memory, and can cost quality | [23](23_model_and_gpu.md) |
| **Quarantine** | The closed room in which every new file is checked before anything else may read it | [26](26_hostile_documents.md) |
| **Query rewriting** | A model turns a vague question into a clear one before the search | [12](12_context_budget.md) |
| **Quota** | A fixed number of places for each kind of source | [10](10_two_stage_retrieval.md) |

## R

| Word | Meaning | Chapter |
|---|---|---:|
| **RAG** | Retrieval-augmented generation. Search first, then write from what was found | [3](03_rag_from_first_principles.md) |
| **Recall@k** | The share of all right results that are among the first k | [15](15_evaluation.md) |
| **Release gate** | A program that runs the golden set and stops a release when a number falls | [15](15_evaluation.md) |
| **Reranker** | A slower, better model that sorts the first results again | [7](07_fusion_and_reranking.md) |
| **RRF** | Reciprocal rank fusion. Merges rankings by position and ignores scores | [7](07_fusion_and_reranking.md) |

## S

| Word | Meaning | Chapter |
|---|---|---:|
| **Sparse vector** | A long list with few entries, one for each word that occurs. Used for keywords | [5](05_keyword_search.md) |
| **System of record** | The database that holds the truth. Here it is PostgreSQL | [8](08_from_documents_to_data.md) |

## T

| Word | Meaning | Chapter |
|---|---|---:|
| **Token** | A word or a piece of a word, the unit in which models read and are paid | [3](03_rag_from_first_principles.md) |
| **Tokenizer** | The program that cuts text into tokens | [5](05_keyword_search.md) |
| **Top-k** | The k best results | [3](03_rag_from_first_principles.md) |
| **Treatment** | What later decisions did to a case: good, questioned, reversed, overruled | [11](11_rules_that_change.md) |

## V

| Word | Meaning | Chapter |
|---|---|---:|
| **Versioned key** | A clause number together with its edition, such as `2020:5.1` | [11](11_rules_that_change.md) |
| **vLLM** | A widely used program that serves language models on your own graphics card | [23](23_model_and_gpu.md) |

---

Previous: [Solutions](91_solutions.md) · [All chapters](README.md) · Next: [Formulas](93_formulas.md)
