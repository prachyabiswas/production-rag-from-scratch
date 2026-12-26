# 3. RAG from first principles

*A language model writes well and remembers badly. Retrieval gives it the right page to read.*

**After this chapter you can**

- explain why a model invents facts, without using the word “hallucination” as an explanation
- choose between a long prompt, fine-tuning and retrieval
- calculate which half of a RAG system deserves your time

## What a language model does

A language model reads a sequence of tokens and predicts the next one. A **token** is a word or a piece of a word. It learned from a very large body of text, up to some date. What it “knows” is stored in its weights, mixed together, without sources and without dates.

This explains three facts that matter to every client.

- It does not know the client's documents, because they were not in the training text.
- It does not know last month's rule, because training stopped earlier.
- It cannot tell you where a statement comes from. When the exact answer is missing, the most likely continuation is still a fluent sentence. An invented case name is simply a likely-looking case name.

**Retrieval-augmented generation**, RAG, separates knowing from writing ([Lewis and others, 2020](https://arxiv.org/abs/2005.11401)). A search system finds the relevant text. The model reads that text and writes from it. Knowledge lives in a database that you can update, date and cite.

## Three ways to give a model knowledge

| | Put everything in the prompt | Fine-tune the model | Retrieve |
|---|---|---|---|
| Good for | A few documents | Style, format, a fixed skill | Large and changing knowledge |
| New rule on Tuesday | Paste the new text | Train again | Update one row |
| Shows its source | Yes | No | Yes |
| Removes a document | Yes | Practically no | Yes |
| Limit | Size of the context window, cost per question | Facts are learned unreliably | Search quality |

For this firm the choice is clear. The rules change, sources are required, and there are far too many documents for one prompt.

Do not use RAG when you do not need it. If the whole knowledge base is below about 200,000 tokens, roughly 500 pages, you can put all of it in the prompt ([Anthropic, 2024](https://www.anthropic.com/engineering/contextual-retrieval)). This also explains a complaint that you will hear sooner or later: “ChatGPT gave me a better answer.” The client uploaded **one document** to the chat window, so all of it was in the context. Your system had to find the right page among thousands of documents. These are two different exams. [Chapter 27](27_working_with_a_client.md) shows how to run a fair one.

## The formula behind RAG

Let $`x`$ be the question, $`y`$ the answer and $`z`$ a passage from the database. RAG computes

```math
p(y\mid x)=\sum_{z} p(z\mid x)\;p(y\mid x,z)
```

The first factor is the search: how likely is passage $`z`$ for this question? The second is the writing: how likely is answer $`y`$, given the question and that passage? The answer is good only when both factors are good.

For daily work a simpler version is enough. Let $`R`$ be the share of questions for which all needed evidence reaches the model. Let $`a`$ be the share of correct answers when it does, and $`b`$ when it does not. Then

```math
\text{correct}=R\cdot a+(1-R)\cdot b
```

#### Worked example: Where should you spend next week?

Measured: $`R=0.80`$, $`a=0.95`$, $`b=0.10`$.

Now: $`0.80\times0.95+0.20\times0.10=0.76+0.02=0.78`$.

**Option A, a better model:** $`a`$ rises to $`0.99`$. Then $`0.80\times0.99+0.20\times0.10=0.812`$. A gain of 3.2 points.

**Option B, better search:** $`R`$ rises to $`0.92`$. Then $`0.92\times0.95+0.08\times0.10=0.882`$. A gain of 10.2 points.

Option B wins by a factor of three. When $`R`$ is far below 1, search is the bottleneck, and the best model in the world cannot give you more than about $`R`$.

## Two pipelines

A RAG system is two programs that share a database.

**Offline (ingestion)** runs when documents change. It loads, cleans, parses, cuts, embeds and stores. It may take hours, and it must be repeatable.

**Online (answering)** runs for each question. It checks the question, searches, selects, builds the prompt, writes and verifies. It has seconds.

Most beginners spend their time on the online part, because that is the part that talks. Most quality is won or lost offline.

## Six words that you will use every day

| Word | Meaning |
|---|---|
| Context window | The largest number of tokens that a model can read at once, prompt and answer together |
| Chunk | The unit of text that is stored and found |
| Top-k | Take the k best results |
| Grounded | Every statement is supported by the retrieved text |
| Hallucination | A statement that is false, or not supported by the sources |
| Context engineering | Deciding exactly what the model gets to read, and in what order |

## Four settings of a model that you will meet

| Setting | What it does | In this project |
|---|---|---|
| Temperature | How freely the model picks among likely next tokens. 0 always takes the most likely one | 0, because the same question should get the same answer |
| Maximum output | Where the answer is cut off, finished or not | Set it, and reserve these tokens in the budget ([chapter 12](12_context_budget.md)) |
| Response format | A schema that the output must follow, as JSON | Always: a program reads the answer first ([chapter 13](13_answers_with_proof.md)) |
| System prompt | Rules that stand in front of every request | Short, numbered, one job per rule |

A setting never adds knowledge. If the right clause is missing from the context, no temperature brings it back.

A bigger context window does not remove the need for search. Models use the beginning and the end of a long input better than the middle ([Liu and others, 2023](https://arxiv.org/abs/2307.03172)), and you pay for every token on every question.

### Check yourself

1. Why can a model state a false case name with full confidence?
2. A client has 300 pages that change twice a year. Would you build RAG?
3. $`R=0.5`$, $`a=0.9`$, $`b=0.1`$. What is the share of correct answers? What is the highest value you can reach by improving only the model?

<details>
<summary>Answers</summary>

1. It predicts likely text, and a well-formed name is likely text.
2. Try the full text in the prompt first. It may be enough.
3. 0.45 + 0.05 = 0.50. With a = 1 it is 0.50 + 0.05 = 0.55.

</details>

---

Previous: [Five ways simple RAG fails](02_why_simple_rag_fails.md) · [All chapters](README.md) · Next: [Embeddings and similarity](04_embeddings.md)
