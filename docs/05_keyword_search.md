# 5. Keyword search and identifiers

*Lawyers and engineers speak in names and numbers. For these, a method from the 1990s still beats a neural network.*

**After this chapter you can**

- compute a BM25 score by hand
- explain why a default tokenizer confuses clause 5.3 with clause 3.5
- decide when to search and when to look up

## The idea behind BM25

**BM25** ranks documents by the words that they share with the question ([Robertson and Zaragoza, 2009](https://doi.org/10.1561/1500000019)). Three thoughts are built into it. A rare word says more than a common word. The second mention of a word adds less than the first. A long document should not win only because it is long.

```math
\text{score}(D,Q)=\sum_{t\in Q}\text{IDF}(t)\cdot\frac{f(t,D)\,(k_1+1)}{f(t,D)+k_1\left(1-b+b\,\dfrac{|D|}{\text{avgdl}}\right)}
```

```math
\text{IDF}(t)=\ln\!\left(\frac{N-n_t+0.5}{n_t+0.5}+1\right)
```

Here $`f(t,D)`$ counts the word in the document, $`|D|`$ is the length of the document, avgdl is the average length, $`N`$ is the number of documents and $`n_t`$ is the number that contain the word. Usual settings are $`k_1`$ between 1.2 and 2 and $`b=0.75`$.

#### Worked example: BM25 by hand

Four tiny documents, question “extension fee”, $`k_1=1.5`$, $`b=0.75`$.

| | Text | Length |
|---|---|---:|
| D1 | fee schedule fee waiver | 4 |
| D2 | extension of stay | 3 |
| D3 | extension fee | 2 |
| D4 | travel permission rules | 3 |

Average length: $`12/4=3`$. Each question word appears in 2 of 4 documents, so $`\text{IDF}=\ln\left(\frac{4-2+0.5}{2+0.5}+1\right)=\ln 2=0.693`$ for both.

**D1**: “fee” twice. $`\frac{2\cdot2.5}{2+1.5\,(0.25+0.75\cdot\frac43)}=\frac{5}{3.875}=1.290`$. Score $`0.693\cdot1.290=0.894`$.

**D2**: “extension” once. $`\frac{2.5}{1+1.5\,(0.25+0.75)}=1`$. Score $`0.693`$.

**D3**: both words once. Each gives $`\frac{2.5}{1+1.5\,(0.25+0.5)}=1.176`$. Score $`2\cdot0.693\cdot1.176=1.631`$.

**D4**: no shared word. Score 0.

Ranking: D3, D1, D2. The second “fee” in D1 did not double its score. That is the effect of $`k_1`$.

## The tokenizer decides what a word is

BM25 compares tokens, not strings. Most default tokenizers split at punctuation. Then “5.3” becomes the two tokens “5” and “3”, and so does “3.5”.

> [!NOTE]
> **Measured.** We stored “clause 5.3 text about jobs” and “clause 3.5 text about jobs” in Milvus Lite with the standard analyzer and searched for “5.3”. Both documents received **the same score**. A third text, which mentioned “clause 5” and “3 parts”, was also found.

The repair is to turn every legal identifier into one token that no tokenizer will split, and to add it to the text on both sides: at ingestion and in the question.

[`legalrag/ids.py`](../legalrag/ids.py): Three patterns are enough here. A real project has more, for example 8 CFR 274a.12(c)(26).

<!-- from: legalrag/ids.py -->
```python
CLAUSE = re.compile(r"\b(?:clauses?|cl\.)\s*(\d{1,2}\.\d{1,2})", re.I)
FORM = re.compile(r"\b(?:form\s+)?(N-\d{2,3}[A-Z]?)\b", re.I)
ACT = re.compile(r"\bsection\s+(\d{1,3})\(([a-z])\)", re.I)

def clause_refs(text):
    """Clause numbers cited in a text, in order, without repeats."""
    return list(dict.fromkeys(CLAUSE.findall(text)))

def id_tokens(text):
    """clause 5.3 -> cl_5_3, Form N-210 -> form_n210, section 12(a) -> sec_12a"""
    out = ["cl_" + n.replace(".", "_") for n in CLAUSE.findall(text)]
    out += ["form_" + f.lower().replace("-", "") for f in FORM.findall(text)]
    out += [f"sec_{n}{letter.lower()}" for n, letter in ACT.findall(text)]
    return list(dict.fromkeys(out))

def searchable(text):
    """Text for the keyword index: the original words plus the identifier tokens."""
    return " ".join([text, *id_tokens(text)])
```

**What it produces**

```python
>>> searchable("Clause 5.3 says Form N-210 is needed under section 12(a).")
'Clause 5.3 says Form N-210 is needed under section 12(a). cl_5_3 form_n210 sec_12a'
```

> [!NOTE]
> **Measured.** The 48 questions of the form “What does clause X say?”, share with the right clause in first place:
>
> | Method | Right clause first |
> |---|---:|
> | Dense vectors | 6% |
> | BM25, default tokens | 27% |
> | BM25, identifier tokens | 94% |
> | Lookup by number | 100% |

## If the user names it, look it up

Search is for things that you have to guess. When the question contains “clause 5.3”, there is nothing to guess. Ask the database for that clause, in the edition that applies, and skip the search. The lookup is the first step of `find_laws` in [chapter 10](10_two_stage_retrieval.md).

> [!WARNING]
> **Common mistake.** “We have a powerful model, it will understand clause numbers.” It will not. To an embedding model, “What does clause 5.3 say?” and “What does clause 3.5 say?” have a similarity of 0.99.

## What keyword search cannot do

On questions in everyday language, BM25 finds the right clause first only 40% of the time, and dense search 64%. A client who asks “Can my wife take a job?” shares no important word with a rule about dependent spouses and work permission. Each method is blind where the other one sees. [Chapter 7](07_fusion_and_reranking.md) combines them.

### Check yourself

1. In the worked example, what happens to the score of D1 if “fee” appears three times and the length stays 4?
2. Why must `searchable` be applied to the question as well as to the document?
3. A question says “Form N-88 for my brother”. Which search finds the form, and which finds the family rule?

<details>
<summary>Answers</summary>

1. 3 × 2.5 / (3 + 1.875) = 1.538, so 1.066. It rises, but by less each time.
2. The special token must exist on both sides to match.
3. Keyword search finds the form. Dense search finds the topic of family.

</details>

---

Previous: [Embeddings and similarity](04_embeddings.md) · [All chapters](README.md) · Next: [Vector indexes and Milvus](06_vector_indexes.md)
