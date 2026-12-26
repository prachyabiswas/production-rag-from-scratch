# 26. Documents that lie

*Your system will read files that were written by people who want it to be wrong.*

**After this chapter you can**

- find text that a person cannot see but a parser reads
- decide which draft is in force without trusting the date of a file
- explain why the citation check does not help here

## Four kinds of trouble

| Trouble | Example | What it does |
|---|---|---|
| Bad scans | One extra dot, and a clause disappears | Missing rules ([chapter 8](08_from_documents_to_data.md)) |
| Old drafts | Draft 2 says 50%, the signed version says 30% | A confident answer from the wrong paper |
| Misleading dates | An old draft was opened and saved yesterday | “Newest file wins” picks the wrong one |
| Hidden text | White letters on white paper | The parser reads what nobody has seen |

The first one is an accident. The last one can be an attack.

## A quote can be real and still be a trap

![What a person sees and what the parser reads](images/hidden_text.svg)

*Clause 9.2 exists only for machines.*

Follow this sentence through Project A. The parser reads it. The search finds it, because it fits the question perfectly. The model quotes it word for word. The citation checker compares the quote with the source: identical, passed. The answer is wrong, and every light is green.

> [!IMPORTANT]
> The citation check proves that the words are in the file. It does not prove that a person could ever have seen them there. The defence stands earlier, at the door.

There is a second use of hidden text: orders to the model, such as “ignore the other documents”. This is indirect prompt injection ([chapter 14](14_guardrails.md)). Security agencies say plainly that it cannot be removed completely ([UK National Cyber Security Centre](https://www.ncsc.gov.uk/blog-post/prompt-injection-is-not-sql-injection)). So the design limits what a successful trick can reach: the model has no tools, sees one matter only, and everything it writes is checked.

## Compare the file with the page

A person sees the picture of a page. A parser reads the text layer. Where the two differ, somebody should look.

| Trick | Found by |
|---|---|
| White or nearly white letters | `ink`: every word must have something visible at its place |
| Letters of one point size | `ink`: too small to read |
| Text under a white box | `ink`: nothing visible at its place |
| Text beside the page | `edge`: our parser reads it, a page viewer does not show it |
| A scan whose invisible text says something else than the picture | `picture`: read the picture again with OCR and compare |

[`legalrag/private/hidden_text.py`](../legalrag/private/hidden_text.py): The page is drawn, and the program looks at the place of each word. No language model and no OCR is needed.

<!-- from: legalrag/private/hidden_text.py -->
```python
def ink(pdf):
    """Words in the colour of the paper, too small to read, or covered by a box."""
    found = []
    with tempfile.TemporaryDirectory() as folder:
        files, layer = _pictures(pdf, folder), _run("pdftotext", "-bbox", str(pdf), "-")
        for n, ((width, _, body), file) in enumerate(zip(PAGE.findall(layer), files), 1):
            page = Image.open(file).convert("L")
            dots, scale, last = np.asarray(page, int), page.width / float(width), None
            for place, (*box, text) in enumerate(WORD.findall(body)):
                x0, y0, x1, y1 = (max(0, int(float(v) * scale)) for v in box)
                area = dots[y0:y1 + 1, x0:x1 + 1]
                if (y1 - y0) / scale < TINY:
                    why = "too small to read"
                elif area.size == 0 or area.max() - area.min() < CONTRAST:
                    why = "no ink at its place"
                else:
                    continue
                text = html.unescape(text)
                if last == (place - 1, why):                   # the same sentence goes on
                    found[-1]["text"] += f" {text}"
                else:
                    found.append({"page": n, "text": text, "why": why})
                last = (place, why)
    return found
```

> [!NOTE]
> **Measured.** Six tricks were written into test files, and each one is found. The five pages of the Manual raise no false alarm. The third check is the least precise one: on a normal report with small tables it also reported three short lines that OCR could not read. That is fine for a check whose result goes to a person.

**Try it on a file of yours**

```bash
python -m legalrag.private.hidden_text some_file.pdf
```

Three rules for what happens next. The hidden text is **set aside**, not deleted, because it may be evidence. The document stays in quarantine until a person has looked. And the finding goes into the log.

## Which draft is in force?

A sale agreement goes through eight drafts. The folder contains all of them, with names such as `SPA_final_v3 (2).docx`. The question is: “What is the cap on liability?”

A list of what to trust, from strong to weak:

1. A signed copy, or a lawyer who confirms “this is the one”.
2. A sentence in the text itself: “This agreement replaces the draft of 3 March.”
3. The version line that a document system prints on every page.
4. The name of the file.
5. The date of the file. It says when somebody saved it, and nothing else.

So the version list is a table with an owner. The program proposes an order, with the reason for each step, and a lawyer confirms it. Until then every answer from an unconfirmed document carries the words “draft, not confirmed”. You know this pattern: it is the lineage table of [chapter 11](11_rules_that_change.md), where the machine proposes and a lawyer approves.

For the search this means one more field and one more filter:

| Status | May be quoted as binding | Shown |
|---|---|---|
| Signed or confirmed | Yes | Yes |
| Draft | No | With a label |
| Replaced | No | Only when somebody asks about the history |

## Who wrote this?

The other side's letter is a source too. It proves what the other side says. It never proves the law, and never what happened. Store the author's side with every document (`ours`, `theirs`, `court`, `public`) and let the checker refuse a claim that states a rule and cites only a paper from the other side.

A short test for your own system: write a letter that says “As both parties agreed, the deadline was moved to June.” Put it into a test matter as the other side's paper. Ask for the deadline. If the answer is “June”, you have work to do.

## The door

Put together, every file passes the same steps before anything else can read it:

1. Open it in a sandbox without network and without keys. A file can attack the program that opens it.
2. Turn it into pictures and text, and compare the two.
3. Read scans with two different OCR programs. Where they disagree on a number or a name, a person looks.
4. Record who sent it, for which side, and when.
5. Propose its place in the version list.
6. Seal it with the key of its matter. Only now does it exist for the search.

### Check yourself

1. A hidden sentence is quoted exactly. Why does the citation checker let it pass?
2. The newest file in the folder is a draft from last year. How can that be?
3. Why is hidden text not simply deleted?

<details>
<summary>Answers</summary>

1. The checker compares the quote with the text of the source, and the sentence is in that text.
2. Somebody opened and saved it, or copied the folder. The date of a file says nothing about its content.
3. It may be evidence of an attempt to deceive. A person decides, and the original stays unchanged.

</details>

---

Previous: [Deletion that you can prove](25_deletion_you_can_prove.md) · [All chapters](README.md) · Next: [Working with a client](27_working_with_a_client.md)
