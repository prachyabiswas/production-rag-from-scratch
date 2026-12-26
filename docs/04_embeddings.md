# 4. Embeddings and similarity

*A machine cannot compare meanings, but it can compare lists of numbers. The art is in making the list.*

**After this chapter you can**

- compute cosine similarity by hand and explain why vectors are normalised
- predict which questions an embedding model will get wrong
- choose a model with a small, fair test instead of a leaderboard

## From text to a vector

An **embedding model** reads a text and returns a list of numbers, a vector, usually with 384 to 3,072 entries. It was trained on millions of pairs of texts that belong together, such as a question and its answer. Training pushed the vectors of such pairs close together and the vectors of unrelated texts apart ([Reimers and Gurevych, 2019](https://arxiv.org/abs/1908.10084)). The result is a map in which near means similar.

The model embeds the question and the documents separately. This design is called a **bi-encoder**. It is fast, because all documents are embedded once, in advance. Its weakness is that it must squeeze a whole text into one point before it knows the question.

## Three ways to measure “near”

For vectors $`a`$ and $`b`$ with $`d`$ entries:

```math
a\cdot b=\sum_{i=1}^{d}a_i b_i\qquad \cos(a,b)=\frac{a\cdot b}{\lVert a\rVert\,\lVert b\rVert}\qquad \lVert a-b\rVert^2=\sum_{i=1}^{d}(a_i-b_i)^2
```

![Cosine similarity is the cosine of the angle between two vectors](images/angle.svg)

*Cosine looks only at direction. It ignores how long the vectors are.*

If every vector is scaled to length 1, the three measures agree on the ranking, because $`\lVert a-b\rVert^2=2-2\,(a\cdot b)`$. So we normalise once, when we embed, and then use the plain dot product, which is the fastest.

#### Worked example: Why you normalise

Question $`q=(1,2,2)`$. Clause $`a=(2,2,1)`$. Clause $`c=(6,3,2)`$.

**Dot products.** $`q\cdot a=2+4+2=8`$. $`q\cdot c=6+6+4=16`$. By dot product, $`c`$ wins.

**Lengths.** $`\lVert q\rVert=\sqrt{1+4+4}=3`$, $`\lVert a\rVert=\sqrt{4+4+1}=3`$, $`\lVert c\rVert=\sqrt{36+9+4}=7`$.

**Cosines.** $`\cos(q,a)=\frac{8}{3\cdot3}=0.889`$ and $`\cos(q,c)=\frac{16}{3\cdot7}=0.762`$. Now $`a`$ wins.

The dot product was fooled by the length of $`c`$. It pointed in a worse direction but was longer.

## What embeddings cannot see

These similarities were computed with a small open model, all-MiniLM-L6-v2. Look at rows two to five.

| Relation | Text 1 | Text 2 | Cosine |
|---|---|---|---:|
| Same meaning, other words | Can my wife take a job? | A dependent spouse may apply for a work card. | 0.44 |
| Opposite meaning | The spouse may work while the renewal is pending. | The spouse may not work while the renewal is pending. | 0.96 |
| Another clause number | What does clause 5.3 say? | What does clause 3.5 say? | 0.99 |
| Another year | The rule in force on 1 March 2021 | The rule in force on 1 March 2026 | 0.88 |
| Another amount | Form N-210 costs 410 marks. | Form N-210 costs 520 marks. | 0.91 |
| No relation | Can my wife take a job? | Translations need a certificate. | 0.07 |

Opposite statements, different clauses, different years and different amounts all look almost identical. Two texts with the same meaning but other words look far less similar. An embedding measures what a text is **about**. It does not measure whether it is true, current, or the exact item that you asked for.

> [!IMPORTANT]
> Use embeddings to find the topic. Use filters for dates, exact tokens for numbers and names, and a reader (a reranker, a model or a person) for “not”.

## Give each chunk its address

A clause taken out of its manual loses its context. “The holder may work for any employer” does not say who the holder is. So we put a breadcrumb in front of the text before we embed it:

**What is embedded for clause 1.3**

```text
Migration Manual > Section 1. Work Permission for Dependent Spouses > Clause 1.3 Scope of work permission
A Work Permission Card issued to a D-4 spouse is open. The holder may work for any employer ...
```

> [!NOTE]
> **Measured.** On 96 everyday questions, the breadcrumb raised “right clause among the first three” from 82% to 88%. It costs nothing at question time.

A stronger version of this idea asks a language model to write one or two sentences of context for each chunk. Anthropic reported that this, combined with keyword search, cut failed retrievals by 49%, and by 67% with a reranker ([Anthropic, 2024](https://www.anthropic.com/engineering/contextual-retrieval)). For law, the breadcrumb from the document's own structure is free and exact, so start there.

## Choosing a model

Do not pick from a leaderboard. Pick with your own questions. Split them into two halves. Choose on the first half, called **dev**. Report the score of the second half, called **test**, which played no part in the choice.

| Model | Dev: right clause first | Test: right clause first | Test: in the first three |
|---|---:|---:|---:|
| all-MiniLM-L6-v2 | 56% | 71% | 94% |
| bge-small-en-v1.5, 8-bit | 69% | 83% | 94% |

Both models have 384 dimensions and run on a laptop. The second is clearly better on this data. The main experiment uses the first one, and [chapter 16](16_results.md) swaps in the second at the end, so that you can see how one better part improves the whole.

Check five more things before you decide: the maximum input length (here everything after 256 tokens is cut, without a warning), the languages, whether the model needs a prefix for questions, the licence, and whether the text may leave the building.

[`legalrag/embed.py`](../legalrag/embed.py): One class, two back ends. Mean pooling averages the token vectors, then the result is scaled to length 1.

<!-- from: legalrag/embed.py -->
```python
class Embedder:
    dim = 384

    def __init__(self, path=os.getenv("EMBED_DIR"), pool="mean", prefix=""):
        self.pool, self.prefix = pool, prefix     # both fixed by the model's authors
        self.onnx = _Onnx(path, 256) if path else None
        if not path:
            from sentence_transformers import SentenceTransformer
            self.st = SentenceTransformer(EMBED_NAME)

    def __call__(self, texts, batch=32):
        """Embed documents. Every vector has length 1."""
        if not self.onnx:
            return self.st.encode(list(texts), normalize_embeddings=True,
                                  batch_size=batch)
        out = []
        for i in range(0, len(texts), batch):
            hidden, mask = self.onnx(list(texts[i:i + batch]))
            v = hidden[:, 0] if self.pool == "cls" else (
                (hidden * mask[..., None]).sum(1) / mask.sum(1, keepdims=True))
            out.append(v / np.linalg.norm(v, axis=1, keepdims=True))
        return np.vstack(out).astype(np.float32)

    def query(self, text):
        """Embed a question. Some models need a prefix here, and only here."""
        return self([self.prefix + text])[0]
```

## Four mistakes

- **Two models in one index.** Vectors from different models cannot be compared. If you change the model, you embed everything again.
- **Silent truncation.** A long clause is cut and the end is never searchable. Compare token counts with the model's limit during ingestion.
- **Forgotten prefix.** Some models expect a phrase such as “Represent this sentence for searching relevant passages:” before the question. Without it they lose quality and give no error.
- **One vector for a long case.** The average of twenty topics is near none of them. Cut it first.

### Check yourself

1. Two unit vectors have a dot product of 0.8. What is their squared distance?
2. Why does “may work” sit so close to “may not work” in the map?
3. You change the embedding model on Friday evening. What must happen before Monday?

<details>
<summary>Answers</summary>

1. 2 − 2 × 0.8 = 0.4.
2. The two sentences are about the same topic and share almost all words.
3. Every chunk must be embedded again into a new collection, and the golden set must pass before you switch.

</details>

---

Previous: [RAG from first principles](03_rag_from_first_principles.md) · [All chapters](README.md) · Next: [Keyword search and identifiers](05_keyword_search.md)
