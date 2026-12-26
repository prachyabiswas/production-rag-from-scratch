import { useState } from "react";

type Source = { sid: string; kind: "law" | "case"; label: string; text: string };
type Claim = { text: string; sources: string[]; quote: string };
type Result = { status: string; claims: Claim[]; sources: Source[]; message: string };

/** POST /ask answers with server-sent events. EventSource cannot POST, so we read the stream. */
async function* ask(question: string, asOf: string, token: string) {
  const res = await fetch("/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ question, as_of: asOf }),
  });
  if (!res.ok || !res.body) throw new Error(`The server answered ${res.status}`);
  const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  for (;;) {
    const { value, done } = await reader.read();
    if (done) return;
    buffer += value;
    const parts = buffer.split("\n\n");
    buffer = parts.pop() ?? "";                      // the last piece may be incomplete
    for (const p of parts) {
      const [event, data] = p.split("\n");
      yield { kind: event.slice(7), data: JSON.parse(data.slice(6)) };
    }
  }
}

function Marked({ text, quote }: { text: string; quote: string }) {
  const at = quote ? text.toLowerCase().indexOf(quote.toLowerCase().replace(/\.$/, "")) : -1;
  if (at < 0) return <>{text}</>;
  const end = at + quote.replace(/\.$/, "").length;
  return <>{text.slice(0, at)}<mark>{text.slice(at, end)}</mark>{text.slice(end)}</>;
}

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
