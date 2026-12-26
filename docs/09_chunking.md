# 9. Chunking: search small, read large

*The author of a law has already cut it into clauses. Use that cut, and let every small piece know the section it came from.*

**After this chapter you can**

- explain the tension that parent-child chunking resolves
- choose sizes for children and parents with a rule, not a habit
- say what a framework gives you and where your own code must begin

## The tension

A small chunk has one topic, so its vector points clearly at that topic. Search likes small chunks. But a small chunk leaves out the condition in the next clause.

A large chunk contains the conditions. But its vector is an average of many topics and matches nothing well.

**Parent-child chunking** refuses the compromise. The child is searched. The parent is read.

![Search the child, read the parent](images/parent_child.svg)

*The child carries a pointer to its parent.*

Someone asks: “How does my wife get the work card?” Clause 1.2, “How to apply”, is the best match. The system finds clause 1.2 and then reads the whole of Section 1, because clause 1.1 says who qualifies at all, and an answer without that condition misleads.

## Why the standard methods fail on law

| Method | How it cuts | What goes wrong with law |
|---|---|---|
| Fixed windows | Every n words, with overlap | Cuts inside clauses, mixes two rules, loses the number |
| Recursive | At paragraphs, then sentences, until small enough | Better cuts, but still no clause number, no section, no link |
| Semantic | Where the meaning changes between sentences | Clauses of one section are close in meaning, so borders are missed. Slow, and different on each run of a new model |
| Page by page | At page breaks | Page breaks mean nothing |
| **By structure** | At the headings that the author wrote | Needs a parser. Gives number, title, parent and edition for free |

If a document has a structure, the author has already done the chunking. Use the structure.

## The code

[`legalrag/chunk.py`](../legalrag/chunk.py): Every child knows its parent, its edition, its dates and the clauses that it mentions.

<!-- from: legalrag/chunk.py -->
```python
def split_long(text, max_words=180):
    """Cut an oversized clause at sentence ends only."""
    parts, buf = [], []
    for sentence in re.split(r"(?<=[.;])\s+", text):
        if buf and sum(len(s.split()) for s in buf + [sentence]) > max_words:
            parts.append(" ".join(buf)); buf = []
        buf.append(sentence)
    return parts + [" ".join(buf)] if buf else parts

def build_law_chunks(clauses, edition, valid_from, valid_to):
    """Return (parents, children) for one edition of the manual."""
    parents, children = {}, []
    for c in clauses:
        pid = f"L{edition}-{c.section}"
        head = f"Section {c.section}. {c.section_title}"
        parent = parents.setdefault(
            pid, {"id": pid, "edition": edition, "title": head, "clauses": []})
        parent["clauses"].append({"number": c.number, "title": c.title, "text": c.text})
        for i, piece in enumerate(split_long(c.text)):
            crumb = f"Migration Manual > {head} > Clause {c.number} {c.title}"
            body = f"{crumb}\n{piece}"
            children.append({
                "id": f"L{edition}-{c.number}" + (f"#{i}" if i else ""),
                "parent_id": pid, "key": f"{edition}:{c.number}", "clause": c.number,
                "edition": edition, "valid_from": valid_from, "valid_to": valid_to,
                "refs": clause_refs(piece), "text": body,
                "sparse_text": searchable(body)})
    return parents, children
```

Look at what each child carries: `parent_id` for the expansion, `key` for lineage, `valid_from` and `valid_to` for the date filter, `refs` for the cross-references, `text` with the breadcrumb for the vector, and `sparse_text` with identifier tokens for keywords. The chunk is small. Its record is rich.

## Choosing the sizes

Use the natural unit first. A child is a clause, a parent is a section. Then check two limits.

- **A child must fit into the embedding model.** Ours cuts at 256 tokens, so a clause above 180 words is split at sentence ends. All parts keep the same clause number and parent.
- **A parent should use at most about half of the context budget.** If a section is larger, do not cut it blindly. Keep the winning clause and drop its less important neighbours one by one. [Chapter 12](12_context_budget.md) does this automatically.

## What the parent buys

> [!NOTE]
> **Measured.** On 96 everyday questions, the search put the right **clause** first 69% of the time, but the right **section** 77% of the time. The parent forgives a near miss.
>
> Example: “Once the spouse has the card, is she tied to one company?” The search chose clause 1.4. The answer is in clause 1.3, the paragraph just above it. Because the model reads the whole section, it still has the right text.
>
> For questions that need two or more clauses, the share with everything in the context rose from 65% to 90% when parents and cross-references were added.

## The same idea with LangChain

Many teams connect such a system with LangChain. It has a retriever that searches children and returns parents. With our own chunks inside it, the core is short:

[`scripts/langchain_version.py`](../scripts/langchain_version.py): `id_key` connects the children in Milvus with the parents in the document store.

<!-- from: scripts/langchain_version.py -->
```python
vectors = Milvus(LabEmbeddings(), collection_name="lc_laws", drop_old=True,
                 connection_args={"uri": "data/langchain.db"},
                 index_params={"index_type": "FLAT", "metric_type": "COSINE"})
retriever = MultiVectorRetriever(vectorstore=vectors, docstore=InMemoryStore(),
                                 id_key="parent_id", search_kwargs={"k": 1})

def whole(parent):
    text = "\n\n".join(f"Clause {c['number']} {c['title']}\n{c['text']}"
                       for c in parent["clauses"])
    return Document(text, metadata={"title": parent["title"]})

vectors.add_documents([
    Document(c["text"], metadata={"parent_id": c["parent_id"], "clause": c["clause"]})
    for c in children])
retriever.docstore.mset([(pid, whole(p)) for pid, p in parents.items()])
```

**Result of the script**

```text
Can the wife of a W-1 holder start her own business?
  child found : clause 1.1
  parent read : Section 1. Work Permission for Dependent Spouses (297 words)
```

The search missed again, because self-employment is in clause 1.3. The parent saved the answer.

LangChain also has a `ParentDocumentRetriever` that does the cutting itself, by size. For law, do the cutting yourself and give the framework finished pieces. A framework is good at connecting parts. It does not know what a clause is.

It does not give you the rest: fixed places for each kind of source, dates, lineage, budgets, citation checks. So this project uses plain Python for the core. Every step can be read, tested and explained.

## Cases need a different knife

A decision has no clauses. It has facts, a question, reasoning and a result, often over many pages. Cut it at its own headings or paragraphs, then repeat a short header in front of each piece: name, date, result, and the clauses that the whole decision cites. Without this header, a paragraph such as “We agree with the officer” is worthless. The cases in this project are one paragraph long, so each one is a single chunk.

### Check yourself

1. What exactly is stored in the vector database: the child, the parent, or both?
2. A section has 9,000 words. Name one bad and one good way to handle it.
3. Why does each part of a split clause keep the same clause number?

<details>
<summary>Answers</summary>

1. The child is embedded and searched. The parent is stored once, elsewhere, and fetched by its id.
2. Bad: cut it in the middle. Good: keep the winning clause whole and add neighbours by priority until the budget is full.
3. A citation must point to the clause, not to an accident of our chunker.

</details>

---

Previous: [From messy documents to a system of record](08_from_documents_to_data.md) · [All chapters](README.md) · Next: [Two collections, two stages](10_two_stage_retrieval.md)
