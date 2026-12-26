# 22. When nothing may leave the building

*A second client, a harder contract. The design of Project A survives, and three new things decide whether it is safe.*

**After this chapter you can**

- list what changes when the cloud is forbidden, and what does not
- explain why a model that was trained on client files breaks this contract
- draw the whole private system and name every check that nothing can skip

## The second client

A firm with about 60 lawyers works for companies that buy each other and for companies that sue each other. It wants an assistant, and it sends a contract with five requirements.

1. **House style.** Answers follow the way in which each team writes.
2. **Withdrawal.** A client may withdraw a matter at any time. Fifteen minutes later nothing of it may be left, including everything that the system learned from it. A lawyer who changes team loses access at once.
3. **No cloud.** One server in the office, no connection to the internet, a fixed budget.
4. **Proof.** Every quote can be checked. Half a year later a partner can still see who asked what and which clause was used, even when the client has withdrawn.
5. **Hostile files.** Scans, wrong dates, old drafts, and documents written by the other side.

Each requirement alone is easy. Together they pull against each other: style is learned from old matters, but a withdrawn matter must be unlearned. The log must prove, and it must forget.

## What stays the same

Everything in chapters 1 to 17. Rules and cases become law and matter files. A clause of a contract is still found small and read with its section. Drafts replace each other as editions do, so the version list is the lineage table under another name. Claims still carry quotes, and code still checks them.

## What is new

![One question opens one matter, and one key forgets it](images/private_overview.svg)

*Four paths instead of one. Preparing and answering are known from Project A. Forgetting a client and moving a lawyer are paths of their own, with their own checks.*

**One question opens one matter.** There is no search across clients. The most dangerous error in such a firm is an answer that mixes two of them, and a system that never opens two vaults for one question cannot make it.

**The model is the least trusted part.** It reads documents that an opponent wrote. So it gets no tools, no network, no memory of earlier questions and no keys. It receives text and returns a form. Everything that decides something is ordinary code: who may read what, which draft is in force, whether a quote is real.

**Nothing is learned that cannot be unlearned.** House style is kept as short notes, formats and term lists, each stored under the key of the matter it came from. Destroy that key, and the style is gone with the files.

## Why not train the model on the old matters?

It is the first idea of almost every client. It fails this contract on one point.

| | Fine-tune on closed matters | Style notes and examples |
|---|---|---|
| Sounds like the firm | Yes | Yes, when a partner chose good notes |
| Remove one client | Train again without its files: hours or days | Destroy one key: seconds |
| Prove that it is removed | Practically impossible | A test finds nothing, and the notes are the same as if the matter had never been read |
| Can repeat a client's words to a stranger | Yes | No, the text is not there |

> [!IMPORTANT]
> A promise to delete decides the architecture. Before you train anything on client data, ask how you will take one client out again.

The strict test for “unlearned” is worth writing down, because it is easy to run: build the style notes from all matters and remove one. Build them again without ever reading that matter. The two results must be identical.

## The room

![Calls come in, none go out](images/office.svg)

*The server never starts a connection. Updates come in on a signed stick, and the backup unit fetches sealed files.*

| Rule | Reason |
|---|---|
| Outgoing traffic is blocked at the switch, not only in the software | A setting can be changed by mistake, a missing route cannot |
| The staff list is pushed in every day, and an alarm rings when it is late | The server cannot ask who has left the firm |
| Law, models and software arrive as signed packages | Offline must not mean out of date |
| Every citation shows the date of the law library | The reader sees how old the knowledge is |
| Files are opened in memory and never stored readable | Destroying a key helps only if no readable copy exists ([NIST, questions and answers on SP 800-88r2](https://csrc.nist.gov/files/pubs/sp/800/88/r2/final/docs/sp800-88r2-faq.pdf)) |

That last row is easy to break without noticing. Temporary files of an OCR program, a swap partition, a debug log with the full prompt: each of them is a readable copy. Look for them before a client does.

## Watch the whole story in one minute

```bash
python scripts/private_demo.py
```

Amy asks about her client. Edward changes to the other team while the model is writing his answer. Then the client withdraws, somebody restores last night's backup, and half a year later a partner reads the log. The script uses the real code of the next chapters, and it needs no model and no network.

**Output**

```text
1. Amy asks:                 “The total liability of the Sellers shall not exceed HK$88,000,000.” (clause 8.2, page 41)
2. Edward moves while the model writes:
   his answer:               refused: No matter with this name is open to you.
   the opposing side:        refused: No matter with this name is open to you.
   an unrelated matter:      opened
3. The client withdraws:     key, index and access gone in 1 ms
   Amy asks again:           refused: No matter with this name is open to you.
   last night's backup:      cannot be read by anybody
4. Six months later, the log: amy, M-014, clause 8.2, page 41, access list 2
   the words:                erased with the matter
   the firm's own paper file: is the text that was used
   the chain of records:     complete
```

One honest remark about line 3. The one millisecond is the time for three small files in a demo. In a real server you also stop running jobs, restart the model so that nothing stays in its memory, delete files on the backup unit, and run the test that finds nothing. Plan ten minutes, promise fifteen.

## The next four chapters

| Chapter | Question | Code |
|---|---|---|
| [chapter 23](23_model_and_gpu.md) | Does the model fit, and how long do people wait? | `legalrag/private/sizing.py` |
| [chapter 24](24_walls_between_teams.md) | Who may open what, today and after a change? | `legalrag/private/walls.py` |
| [chapter 25](25_deletion_you_can_prove.md) | How do you delete a client and still keep proof? | `legalrag/private/keys.py`, `audit.py` |
| [chapter 26](26_hostile_documents.md) | What if the document itself lies? | `legalrag/private/hidden_text.py` |

A complete prototype of such an assistant, with real Hong Kong statutes in two languages and 176 test questions, is in [private-legal-ai-hk](https://github.com/prachyabiswas/private-legal-ai-hk).

### Check yourself

1. Which of the five requirements rules out fine-tuning, and why?
2. Why does the system refuse a search across all matters, although a partner may see several of them?
3. The server has no internet. Name two ways in which client text could still leak.

<details>
<summary>Answers</summary>

1. The withdrawal. The weights of a trained model cannot give back what one client put in.
2. Because an answer that mixes two clients is the worst error in this firm. One question, one vault makes it impossible.
3. A readable temporary file on a disk that is later sold, and an answer shown to a colleague from the other team. Backups and debug logs also count.

</details>

---

Previous: [Build, buy, or use an agent?](21_build_buy_or_agent.md) · [All chapters](README.md) · Next: [Choosing the model and the graphics card](23_model_and_gpu.md)
