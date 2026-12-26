# 91. Solutions

*Every step is shown. Compare the way, not only the result.*

## Calculation: solutions

### A1. Dot product against cosine

**Step 1, dot products.** $`u\cdot v=3\cdot4+4\cdot3+0\cdot0=24`$ and $`u\cdot w=3\cdot6+4\cdot8+0\cdot24=50`$. By dot product, $`w`$ is first.

**Step 2, lengths.** $`\lVert u\rVert=\sqrt{9+16}=5`$, $`\lVert v\rVert=\sqrt{16+9}=5`$, $`\lVert w\rVert=\sqrt{36+64+576}=\sqrt{676}=26`$.

**Step 3, cosines.** $`\cos(u,v)=\dfrac{24}{5\cdot5}=0.96`$ and $`\cos(u,w)=\dfrac{50}{5\cdot26}=0.385`$. By cosine, $`v`$ is first, and clearly.

**Step 4, squared distance** of $`u`$ and $`v`$ after scaling to length 1: $`2-2\cdot0.96=0.08`$.

The first ranking was wrong only because $`w`$ is five times as long as the others.

### A2. BM25 for “job period”

**Step 1, lengths.** 5, 3, 2 and 6 words. The average is $`16/4=4`$.

**Step 2, rarity.** “job” is in D1, D3 and D4, so $`n=3`$. “period” is in D1 and D2, so $`n=2`$.

```math
\text{IDF(job)}=\ln\left(\frac{4-3+0.5}{3+0.5}+1\right)=\ln1.4286=0.357
```

```math
\text{IDF(period)}=\ln\left(\frac{4-2+0.5}{2+0.5}+1\right)=\ln2=0.693
```

**Step 3, the factor of a word** that occurs $`f`$ times: $`\dfrac{2.5\,f}{f+1.5\,L}`$ with the length part $`L=0.25+0.75\cdot\frac{\text{length}}{4}`$.

| | Length | $`L`$ | $`f`$ | Factor |
|---|---:|---:|---:|---:|
| D1 | 5 | 1.1875 | 1 for each word | $`2.5/2.7813=0.899`$ |
| D2 | 3 | 0.8125 | 1 | $`2.5/2.2188=1.127`$ |
| D3 | 2 | 0.6250 | 1 | $`2.5/1.9375=1.290`$ |
| D4 | 6 | 1.3750 | 2 | $`5/4.0625=1.231`$ |

**Step 4, scores.**

| | Words found | Score |
|---|---|---:|
| D1 | job, period | $`(0.357+0.693)\cdot0.899=0.944`$ |
| D2 | period | $`0.693\cdot1.127=0.781`$ |
| D3 | job | $`0.357\cdot1.290=0.460`$ |
| D4 | job, twice | $`0.357\cdot1.231=0.439`$ |

**Ranking:** D1, D2, D3, D4. D4 contains “job” twice and is still last, because it is long and “job” is a common word here.

### A3. Fusion of three lists

| | Dense | Keywords | Titles | Sum |
|---|---:|---:|---:|---|
| P | 1 | 3 | – | $`1/61+1/63=0.03227`$ |
| Q | 2 | 1 | 2 | $`1/62+1/61+1/62=0.04865`$ |
| R | 3 | – | – | $`1/63=0.01587`$ |
| S | 4 | 4 | – | $`1/64+1/64=0.03125`$ |
| T | – | 2 | 1 | $`1/62+1/61=0.03252`$ |

**Ranking:** Q, T, P, S, R. Q is on all three lists and never below second place. That is what RRF rewards.

### A4. nDCG and MRR

**Step 1, DCG** for places 2 and 3: $`\dfrac{1}{\log_2 3}+\dfrac{1}{\log_2 4}=0.631+0.500=1.131`$.

**Step 2, the best list.** Three relevant documents exist, so the best list has them at places 1, 2 and 3: $`1+0.631+0.500=2.131`$.

**Step 3.** $`\text{nDCG@5}=1.131/2.131=0.531`$.

**Step 4, MRR.** The reciprocal ranks are $`\frac12`$, $`1`$ and $`0`$. The average is $`1.5/3=0.5`$. A question without a hit counts as zero. Do not leave it out.

### A5. Memory of the index

**Four bytes per number.** $`4d+8M=4\cdot1024+8\cdot32=4096+256=4352`$ bytes per vector. Times 8 million: $`34.8`$ GB.

**One byte per number.** $`1024+256=1280`$ bytes per vector, together $`10.2`$ GB.

The links are not compressed, so the saving is a factor of $`3.4`$ and not $`4`$.

### A6. Which project first?

| | $`R`$ | $`a`$ | $`b`$ | Share of correct answers |
|---|---:|---:|---:|---|
| Today | 0.70 | 0.92 | 0.05 | $`0.70\cdot0.92+0.30\cdot0.05=0.659`$ |
| A | 0.70 | 0.97 | 0.05 | $`0.70\cdot0.97+0.30\cdot0.05=0.694`$ |
| **B** | **0.85** | 0.92 | 0.05 | $`0.85\cdot0.92+0.15\cdot0.05=0.790`$ |
| C | 0.70 | 0.92 | 0.02 | $`0.70\cdot0.92+0.30\cdot0.02=0.650`$ |

B is best by far. C even lowers the share a little.

The argument for C: today $`1-0.659=34\%`$ of the answers are wrong, and users see them. With C, most answers without evidence turn into “not found”. For a law firm, a wrong answer costs far more than no answer. So do B first, and C as well.

### A7. History through a split and a merge

**2026:3.2.** Its older versions are 2024:3.2, then 2022:3.2, then 2020:3.1, because 3.1 was split. The history is {2026:3.2, 2024:3.2, 2022:3.2, 2020:3.1}.

**2026:9.1.** Its older versions are 2024:9.1, then 2022:9.1, then both 2020:9.1 and 2020:9.2, because these were merged. The history is {2026:9.1, 2024:9.1, 2022:9.1, 2020:9.1, 2020:9.2}.

**The shared key** of 2026:3.1 and 2026:3.2 is 2020:3.1. A case that cites it may be about either half of the old rule. The search returns it for both, and similarity decides the order. Mark such cases, so that the lawyer knows that the old clause was wider.

### A8. Filling 900 tokens

| Unit | Tokens | Total if taken | Decision |
|---|---:|---:|---|
| Winning clause | 180 | 180 | keep |
| Referenced clause | 90 | 270 | keep |
| Second match | 160 | 430 | keep |
| Case 1 | 240 | 670 | keep |
| Sibling clause a | 150 | 820 | keep |
| Sibling clause b | 130 | 950 | skip |
| Case 2 | 230 | 1050 | skip |
| Case 3 | 75 | 895 | keep |

Six units with **895** tokens. Case 3 enters although the better case 2 does not. This is a choice. The alternative is to stop at the first unit that does not fit. Test which one gives better answers.

### A9. The cascade

**Average.** $`0.01+0.97\cdot0.02+0.97\cdot0.10\cdot500=0.01+0.02+48.5=48.5`$ ms.

**Share that waits for the judge.** $`0.97\cdot0.10=9.7\%`$.

**95th percentile.** More than 5% of the requests wait for the judge, so the 95th percentile is about **500 ms**. The average hides it.

### A10. Kappa

**Step 1, observed agreement.** $`p_o=(40+3)/50=0.86`$.

**Step 2, how often each says “correct”.** Lawyer: $`(40+2)/50=0.84`$. Judge: $`(40+5)/50=0.90`$.

**Step 3, agreement by chance.** $`p_e=0.84\cdot0.90+0.16\cdot0.10=0.756+0.016=0.772`$.

**Step 4.** $`\kappa=\dfrac{0.86-0.772}{1-0.772}=0.386`$.

Do not use this judge yet. 86% agreement sounds good, but it accepted 5 of the 8 wrong answers.

### A11. Progress or luck?

**Version B, 9 to 1.** $`p=2\cdot\dfrac{1+10}{2^{10}}=\dfrac{22}{1024}=0.021`$. This is convincing.

**Version C, 12 to 5.** $`p=2\cdot\dfrac{1+17+136+680+2380+6188}{2^{17}}=2\cdot\dfrac{9402}{131072}=0.143`$. This is not convincing, although C repaired more questions than B.

**Questions needed.** $`n\approx16\cdot0.9\cdot0.1/0.03^2=1600`$ per version. This is why you test both versions on the same questions.

### A12. Cost per question

**Model.** $`(3500\cdot1+300\cdot5)/10^6=\text{USD }0.005`$. With 5% repairs: $`\text{USD }0.00525`$.

**At 2,500 questions a month.** Fixed cost $`450/2500=\text{USD }0.18`$. Together **USD 0.185**.

**At 10,000 questions a month.** Fixed cost $`450/10{,}000=\text{USD }0.045`$. Together **USD 0.050**.

### A13. How many users fit on the card?

**Step 1, memory per token.** $`2\cdot32\cdot8\cdot128\cdot2=131{,}072`$ bytes $`=128`$ KB.

**Step 2, one request.** $`8000\cdot128`$ KB is about $`0.98`$ GB.

**Step 3, free memory.** $`24-5-2=17`$ GB.

**Step 4.** $`17/0.98=17.4`$, so **17** requests at the same time. With 4,000 tokens each request needs $`0.49`$ GB, so **34**.

Half of the context means twice the number of users. This is one more reason to spend effort on [chapter 12](12_context_budget.md).

## Judgement: what a good answer contains

### B1. A wrong fee

| Place | How the error arises | Test |
|---|---|---|
| Index | An old edition is still marked as current | Print edition and dates of the source |
| Search | No date filter, or a wrong date was read from the question | Look at `as_of` in the audit record |
| Writing | The model used its memory, or a case that mentions the old fee | Does the cited source contain “410”? If not, why did the citation check not stop it? |

A good answer also names the cache: a stored answer from before the change.

### B2. Three countries, two languages

**Ask first.** Do questions ever compare countries? In which language do users ask? Which text is binding, the original or the translation? How often does each country change its rules?

**A reasonable design:** one collection for laws and one for cases, with the fields country, language, edition, start and end date, clause and refs. The country is a **mandatory** filter, chosen by the user and never guessed silently. Keys contain the country: `DE:2024:5.3`. Use a multilingual embedding model and test it per language. Store both languages of a clause under the same key, and cite the binding one. Separate golden sets, one per country.

### B3. The giant section

The rule in words:

1. The winning clause, always and whole.
2. The clauses that it refers to.
3. Its neighbours, alternating before and after, until the section has used half of the source budget, here 2,500 tokens.
4. The best case, and then the rest by priority.

If the section has sub-headings, use them as a middle level: clause, sub-section, section. Tell the model that the section is incomplete: “Clauses 4.12 to 4.40 are not shown.” Otherwise it may conclude that no other exception exists.

### B4. A wrong row in the lineage table

For questions about 7.3, users see cases on another rule, all marked “cites this rule”. They look convincing. For questions about the true heir of 7.2, old cases are missing.

Four automatic checks can find it:

- Compare the texts of both clauses. Warn when the similarity is low for a row marked “same” or “renumbered”.
- Every clause has at most one heir, unless the row says “split”.
- Report clauses that suddenly have no cases.
- Ask a golden question for each changed clause.

### B5. The wall between two teams

**The wall stands in the database query.** The server takes the list of permitted matters from the signed sign-in token and adds it as a filter to every search, before ranking. It stands a second time at the audit log and at the document viewer.

**It must not stand in the prompt** (“do not mention matter 17”), because the text is then already in the model's hands. **And it must not stand in the screen,** which hides results that the server has already sent. 

Test it with a user who has no rights at all: every search must return nothing.

### B6. The impatient partner

“The other product shows you text before anyone has checked it. Ours reads the sources, writes the answer and then compares every sentence with the source, and only then you see it. If the check fails, you see the sources and not a mistake. You wait a few seconds longer, and in this time you can see what the system is doing. For a restaurant tip I would choose the fast one, for a filing I would choose the checked one.”

### B7. One search box for all matters

A good answer contains these points. The document system shows files that a person opens one by one, while an assistant mixes what it finds into one text. If two clients are mixed in one answer, nobody notices, because the text reads well. Rights change every week, and one forgotten filter shows a stranger's file. So one question opens one matter, and the person chooses it first. What you offer instead: a list of the person's own matters with a search over their names, and a separate, public library of law for all.

### B8. What the script will miss

Good answers name five of these: last night's backup and the older ones, the vector index, the keyword index, cached prompts, the memory of the running model, chat histories, style notes and term lists, temporary files of the OCR program, a swap partition, debug logs, exported reports on laptops, and the audit log itself. With one key per matter, all copies that were sealed become unreadable at once, and only the readable ones remain a problem.

## Code: solutions and measured results

### C1. Reversed meaning

[`solutions/c1_polarity.py`](../solutions/c1_polarity.py): True when only one of the two texts contains a negation.

<!-- from: solutions/c1_polarity.py -->
```python
NEGATION = re.compile(
    r"\b(not|no|never|nor|neither|cannot|without|unless|except)\b|n't\b", re.I)

def polarity_differs(claim, quote):
    return bool(NEGATION.search(claim)) != bool(NEGATION.search(quote))
```

It caught 53 of 71 reversed sentences. The others already contained another negation. On 10 honest paraphrases it raised 3 false alarms, for example “Working is forbidden during the 60 days.” for a source that says “No work is allowed during this period”. So it is useful as a **warning** that marks a claim for the judge. As an error it would block too many good answers.

### C2. Votes with a weight

[`solutions/c2_weights.py`](../solutions/c2_weights.py): Rank fusion in which each list has its own weight.

<!-- from: solutions/c2_weights.py -->
```python
def weighted_rrf(rankings, weights, k=60):
    score = {}
    for ranked, w in zip(rankings, weights):
        for place, doc in enumerate(ranked, 1):
            score[doc] = score.get(doc, 0.0) + w / (k + place)
    return sorted(score, key=lambda d: -score[d])
```

| Weight of the dense list | 0.0 | 0.3 | 0.5 | 0.7 | 0.8 | 0.9 | 1.0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dev, right clause in the first three | 54% | 67% | 71% | 81% | 81% | 77% | 81% |

The best value on dev is reached at 0.7, 0.8 and 1.0. Among equals we take the simplest, 1.0, which means no keyword search at all for everyday questions. On the test half this gives 94%, against 81% with equal weights. Questions with clause numbers go to the lookup and are not affected.

### C3. Places for two rules

[`solutions/c3_two_rules.py`](../solutions/c3_two_rules.py): Three places for the first clause and two for the second, but only when they are close.

<!-- from: solutions/c3_two_rules.py -->
```python
def split_places(retriever, question, laws, as_of, k=5, margin=1.0):
    first, second = laws[0], laws[1] if len(laws) > 1 else None
    close = second and first.get("rerank", 0) - second.get("rerank", -99) < margin
    plan = [(first, 3), (second, 2)] if close else [(first, k)]
    out, seen = [], set()
    for law, places in plan:
        vec = retriever.embed.query(f"{question}\n{law['text']}")
        keys = quoted(retriever.lineage.history(law["key"]))
        where = (f'decided <= {as_of} and treatment == "good" '
                 f'and array_contains_any(refs, {keys})')
        for c in retriever.store.exact("cases", vec, where, k, CASE_OUT):
            if c["id"] not in seen and places > 0:
                seen.add(c["id"]); out.append(c); places -= 1
    return out
```

The share of questions with at least one right case rose from 72% to 79% (gain 7.3 points, 95% interval 2.1 to 13.5). Precision changed by −1.3 points, which is within the noise (−5.2 to 2.5). This is a good trade: fewer questions end up with only wrong cases. It is the first improvement you should add to the code.

### C4. Rules that moved

[`solutions/c4_moved.sql`](../solutions/c4_moved.sql): It returns nine rules: five in section 5 and four in section 10.

<!-- from: solutions/c4_moved.sql -->
```sql
-- Problem C4: rules whose number changed between the 2022 and the 2026 edition.
WITH RECURSIVE path (start_no, edition, clause_no) AS (
    SELECT clause_no, edition, clause_no FROM law_clause WHERE edition = 2022
    UNION
    SELECT p.start_no, l.new_edition, l.new_clause
    FROM   path p
    JOIN   clause_lineage l ON l.old_edition = p.edition AND l.old_clause = p.clause_no
    WHERE  l.new_clause IS NOT NULL)
SELECT p.start_no AS number_2022, p.clause_no AS number_2026, c.title
FROM   path p
JOIN   law_clause c ON c.edition = p.edition AND c.clause_no = p.clause_no
WHERE  p.edition = 2026 AND p.start_no <> p.clause_no
ORDER  BY string_to_array(p.start_no, '.')::int[];
```

The query walks forward, step by step, so it also works when an edition lies in between. A simple comparison of the numbers of 2022 and 2026 would compare different rules.

### C5. Reading the date

[`solutions/c5_as_of.py`](../solutions/c5_as_of.py): The day that a question is about, or `None`.

<!-- from: solutions/c5_as_of.py -->
```python
MONTHS = {m.lower(): i for i, m in enumerate(calendar.month_name) if m}
M = "|".join(MONTHS)

def as_of(question):
    q = question.lower()
    if m := re.search(rf"\b(\d{{1,2}}) ({M}) (20\d\d)\b", q):
        return int(f"{m[3]}{MONTHS[m[2]]:02d}{int(m[1]):02d}")
    if m := re.search(rf"\b({M}) (20\d\d)\b", q):
        return int(f"{m[2]}{MONTHS[m[1]]:02d}15")          # the middle of the month
    years = set(re.findall(r"\b(?:in|under the|during) (20\d\d)\b", q))
    if len(years) == 1 and not re.search(r"\b(before|after|until|since)\b", q):
        return int(f"{years.pop()}0615")                   # the middle of the year
    return None
```

Of the ten historical questions, 7 got a date in the right edition and 3 returned `None`, for example “In 2022, before July, was a person stranded by the border closure in lawful status?” In the 164 questions about today it found 0 dates. That is the behaviour you want: right, or silent. When it returns `None` although the question contains a year, the screen asks: “Which date do you mean?”

### C6. The dot that OCR adds

[`solutions/c6_ocr_headings.py`](../solutions/c6_ocr_headings.py): One more optional dot in the pattern.

<!-- from: solutions/c6_ocr_headings.py -->
```python
TOLERANT = re.compile(r"^Clause\s+(\d+\.\d+)\.?\s+(.+)$")

def parse_scan(pages):
    strict, parse.CLAUSE = parse.CLAUSE, TOLERANT
    try:
        return parse.parse_pages(pages)
    finally:
        parse.CLAUSE = strict
```

On the good scan the strict parser finds 47 of 48 clauses, and 46 of them have exactly the right text. With the tolerant pattern both numbers are 48. The validator told us about the missing clause: “clause 2.4 is out of sequence”. Tolerance has a price: the more forms a pattern accepts, the more often a normal sentence is taken for a heading. Run the tests for all four editions after every change.

### C7. A guest for seven days

There is no single right solution, so here are the tests that yours must pass. The matter closes by itself on day eight, without anybody pressing a button. Nobody can approve their own request. A conflict beats an approval. The opened matter is written into `seen` like any other, so it blocks the opposing side for ever. And the refusal still uses the same single sentence.

---

Previous: [Problems](90_problems.md) · [All chapters](README.md) · Next: [RAG from A to Z](92_glossary.md)
