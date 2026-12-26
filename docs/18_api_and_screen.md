# 18. The API and the screen

*The best answer is worth little if the reader cannot check it. Design the screen for doubt.*

**After this chapter you can**

- stream progress without showing unchecked text
- design a screen on which checking a source takes seconds
- name every state that the screen must handle, not only the happy one

## One endpoint

Building the screen has become easy, not least with AI coding tools. The difficult part is deciding what the screen must say.

[`legalrag/api.py`](../legalrag/api.py): A question comes in, a stream of events goes out.

<!-- from: legalrag/api.py -->
```python
class Ask(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    as_of: date | None = None

def user(authorization: str = Header(default="")):
    """Replace with real sign-in (OIDC). It fails closed: no token, no answer."""
    token = os.getenv("API_TOKEN")
    if not token or not hmac.compare_digest(authorization.encode(),
                                            f"Bearer {token}".encode()):
        raise HTTPException(401, "Sign in first")
    return "demo-user"

@app.post("/ask")
def ask(body: Ask, who: str = Depends(user)):
    day = int((body.as_of or date.today()).strftime("%Y%m%d"))

    def events():
        for kind, item in app.state.pipeline.stream(body.question, day):
            data = item if kind == "stage" else asdict(item)
            if kind == "result":
                data.pop("audit")             # scores and versions stay on the server
            yield f"event: {kind}\ndata: {json.dumps(data)}\n\n"
    return StreamingResponse(events(), media_type="text/event-stream")
```

Three details matter. The length of the question is limited, because unlimited input is an unlimited bill. The date `as_of` is part of the request, because every legal answer belongs to a date. And `user` refuses everybody until real sign-in is configured.

## Stream the progress, not the answer

Chat products show the answer word by word. For law this is a trap. Our citation check needs the complete answer. If you stream the text and the check fails afterwards, the lawyer has already read a false statement.

So we stream what is happening: “Finding the law in force”, “Reading 13 sources”, “Checking every citation”. Then the checked answer appears at once. People wait patiently when they can see that work is being done.

**The event stream for one question**

```text
event: stage
data: "Finding the law in force"

event: stage
data: "Reading 13 sources"

event: stage
data: "Checking every citation"

event: result
data: {"status": "answered", "claims": [{"text": "...", "sources": ["S3"], ...}], ...}
```

## A screen that invites checking

![Screenshot](images/screen.png)

*The screen of this project with its own API behind it. The text of the answer was written by hand for this picture, because no hosted model was available. It then went through the real citation checker.*

| Element | Why it is there |
|---|---|
| Date next to the question | The user sees which law is used, and can go back in time |
| Source button behind each claim | One click opens the source |
| Marked quote inside the source | The eye finds the proof in a second |
| Law in blue, cases in orange | The two kinds of authority are never confused |
| “cites this rule” or “same topic only” | The strength of a case is visible |
| Permanent note under the answer | A research aid, not legal advice |

[`ui/Assistant.tsx`](../ui/Assistant.tsx): The component. It was type-checked and run in a browser.

<!-- from: ui/Assistant.tsx -->
```tsx
export default function Assistant({ token }: { token: string }) {
  const [question, setQuestion] = useState("");
  const [asOf, setAsOf] = useState(new Date().toISOString().slice(0, 10));
  const [stage, setStage] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  const [open, setOpen] = useState<{ sid: string; quote: string } | null>(null);

  const kind = (sid: string) => result?.sources.find(s => s.sid === sid)?.kind ?? "law";

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setResult(null); setOpen(null); setStage("Sending");
    try {
      for await (const m of ask(question, asOf, token))
        m.kind === "stage" ? setStage(m.data) : setResult(m.data);
    } catch (err) {
      setResult({ status: "error", claims: [], sources: [], message: String(err) });
    } finally { setStage(""); }
  }

  return (
    <main>
      <form onSubmit={submit}>
        <input aria-label="Question" placeholder="Ask about the Manual" value={question}
               onChange={e => setQuestion(e.target.value)} required minLength={3} />
        <label>Law in force on <input type="date" value={asOf}
               onChange={e => setAsOf(e.target.value)} /></label>
        <button disabled={!!stage}>Ask</button>
      </form>
      <section aria-live="polite">
        {stage && <p className="stage">{stage}</p>}
        {result?.message && <p className="note">{result.message}</p>}
        {result?.claims.map((c, i) => (
          <p key={i} className="claim">{c.text}{" "}
            {c.sources.map(s => (
              <button key={s} type="button" className={`cite ${kind(s)}`}
                      onClick={() => setOpen({ sid: s, quote: c.quote })}>{s}</button>
            ))}
          </p>
        ))}
        {result?.status === "answered" && <p className="note">
          Research aid, not legal advice. Open every source before you rely on it.</p>}
      </section>
      <aside aria-label="Sources">
        {result?.sources.map(s => {
          const chosen = open?.sid === s.sid;
          return (
            <article key={s.sid} className={`${s.kind} ${chosen ? "open" : ""}`}>
              <h3><span>{s.sid}</span> {s.label}</h3>
              <p>{chosen ? <Marked text={s.text} quote={open.quote} /> : s.text}</p>
            </article>
          );
        })}
      </aside>
    </main>
  );
}
```

React inserts all text as text. The answer can never bring its own HTML or script into the page. This is the defence against improper output handling from [chapter 14](14_guardrails.md).

## Design the other states first

| State | What the user sees |
|---|---|
| Working | The current stage |
| Answered | Claims with sources |
| No answer in the documents | What is missing, and which clauses came closest |
| Check failed twice | “The drafted answer failed its citation check. Read the sources.” and the sources |
| Model is down | The sources |
| Blocked by the guard | A neutral sentence, without details that help an attacker |
| Session expired | Sign in again, with the question still in the box |

A demo shows the second row. A product handles all seven.

## Where the time goes

> [!NOTE]
> **Measured.** Median and 95th percentile per step, on two processor cores, without any graphics card:
>
> | Step | Median, ms | 95th percentile, ms |
> |---|---:|---:|
> | Embed the question | 8.2 | 10.0 |
> | Hybrid search in Milvus Lite | 10.3 | 12.4 |
> | Rerank 12 clauses | 459.6 | 478.4 |
> | Find cases through lineage | 50.5 | 63.6 |
> | Pack the context | 0.1 | 0.1 |
>
> The language model is not in this table. It usually takes seconds, more than everything else together.

This tells you what to optimise. If a user waits eight seconds, saving 20 ms in the search is pointless. Ask for shorter answers, send less context, or choose a faster model.

### Check yourself

1. Why is it wrong to stream a legal answer word by word in this design?
2. The user changes the date to 2021. Which parts of the pipeline behave differently?
3. Which row of the state table would you demonstrate to a sceptical partner?

<details>
<summary>Answers</summary>

1. The citation check needs the whole answer, and an unchecked claim would already be on the screen.
2. The date filter for laws, the lineage start, the upper date limit for cases, and the prompt, which names the date.
3. “No answer in the documents”. It shows that the system knows its limits.

</details>

---

Previous: [Debugging: from symptom to stage](17_debugging.md) · [All chapters](README.md) · Next: [Deployment](19_deployment.md)
