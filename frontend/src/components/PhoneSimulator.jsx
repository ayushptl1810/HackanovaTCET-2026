import { useRef, useState, useEffect } from "react";
import { Phone, PhoneOff, Loader2, Volume2 } from "lucide-react";
import GovHeader from "./GovHeader";
import GovFooter from "./GovFooter";
import { api } from "../api";

// Browser stand-in for the phone line: sends the same webhooks Twilio would,
// then reads the TwiML reply aloud. No telephony or speech API is used.

const DEMO_NUMBER = "+919876543210";
const KEYS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"];

const newNumber = () => `+9100000${String(Math.floor(Math.random() * 1e5)).padStart(5, "0")}`;
const pathOf = (url) => new URL(url, window.location.origin).pathname;
const toLine = (say) => ({ text: say.textContent, lang: say.getAttribute("language") || "en-IN" });

function speak(lines) {
  const synth = window.speechSynthesis;
  if (!synth) return;
  synth.cancel();
  lines.forEach(({ text, lang }) => {
    const u = new SpeechSynthesisUtterance(text);
    u.lang = lang;
    synth.speak(u);
  });
}

export default function PhoneSimulator() {
  const call = useRef(null);
  const [lines, setLines] = useState([]);
  const [gather, setGather] = useState(null);
  const [record, setRecord] = useState(null);
  const [typed, setTyped] = useState("");
  const [words, setWords] = useState("");
  const [busy, setBusy] = useState(false);
  const [live, setLive] = useState(false);

  useEffect(() => () => window.speechSynthesis?.cancel(), []);

  const endCall = () => {
    call.current = null;
    setLive(false); setGather(null); setRecord(null); setTyped(""); setBusy(false);
  };

  const hangUp = () => {
    window.speechSynthesis?.cancel();
    endCall();
  };

  const send = async (path, params = {}) => {
    const session = call.current;
    if (!session) return;
    setBusy(true); setGather(null); setRecord(null); setTyped("");
    const said = [];
    try {
      let next = path;
      let body = params;
      for (let hop = 0; next && hop < 5; hop++) {
        const res = await fetch(next, {
          method: "POST",
          headers: { "X-Simulator": "1" },
          body: new URLSearchParams({ CallSid: session.sid, From: session.from, ...body }),
        });
        if (!res.ok) throw new Error(`The line failed (${res.status}).`);
        const root = new DOMParser().parseFromString(await res.text(), "application/xml").documentElement;
        if (call.current !== session) return; // hung up while waiting
        next = null;
        body = {};
        for (const node of root.children) {
          if (node.tagName === "Say") said.push(toLine(node));
          if (node.tagName === "Gather") {
            said.push(...[...node.children].filter((c) => c.tagName === "Say").map(toLine));
            setGather({
              action: pathOf(node.getAttribute("action")),
              digits: Number(node.getAttribute("numDigits")) || 0,
              finish: node.getAttribute("finishOnKey") || "",
            });
            break; // wait for keys
          }
          if (node.tagName === "Record") { setRecord(pathOf(node.getAttribute("action"))); break; }
          if (node.tagName === "Redirect") { next = pathOf(node.textContent); break; }
          if (node.tagName === "Hangup") { endCall(); break; } // let the last words play
        }
      }
    } catch (e) {
      said.push({ text: e.message, lang: "en-IN" });
      endCall();
    }
    setLines((prev) => [...prev, ...said]);
    speak(said);
    setBusy(false);
  };

  const start = async (from) => {
    if (from === DEMO_NUMBER) await api.demoLogin().catch(() => {}); // ensures the demo profile exists
    call.current = { sid: `sim-${Date.now()}-${Math.random().toString(36).slice(2)}`, from };
    setLines([]); setLive(true);
    send("/api/voice/incoming");
  };

  const press = (key) => {
    if (!gather || busy) return;
    window.speechSynthesis?.cancel();
    if (gather.finish && key === gather.finish) return send(gather.action, { Digits: typed });
    const value = typed + key;
    if (gather.digits && value.length >= gather.digits) return send(gather.action, { Digits: value });
    setTyped(value);
  };

  const sayWords = (e) => {
    e.preventDefault();
    if (!words.trim()) return;
    send(record, { SpeechResult: words.trim() });
    setWords("");
  };

  return (
    <div className="min-h-screen flex flex-col bg-[var(--bg)]">
      <GovHeader />
      <main className="flex-1 wrap py-8 max-w-xl">
        <h1 className="font-heading text-2xl font-extrabold">Phone line simulator</h1>
        <p className="mt-2 text-[var(--muted)]">
          Haqq also works over an ordinary phone call. This page runs the same call menus in your browser,
          so you can try them for free. It is not a real call, and voices depend on your device.
        </p>

        <div className="card mt-6 p-5 rounded-[24px]">
          <div aria-live="polite" className="h-60 overflow-y-auto space-y-2 rounded-xl bg-[var(--surface-2)] p-4 text-[15px]">
            {lines.length === 0 && !busy && <p className="text-[var(--muted)]">Start a call to begin.</p>}
            {lines.map((l, i) => (
              <p key={i} lang={l.lang} ref={i === lines.length - 1 ? (el) => el?.scrollIntoView({ block: "nearest" }) : null}>{l.text}</p>
            ))}
            {busy && <Loader2 className="animate-spin" size={18} />}
          </div>

          {!live ? (
            <div className="mt-4 grid gap-2 sm:grid-cols-2">
              <button className="btn btn-primary" onClick={() => start(newNumber())}><Phone size={16} /> Call as a new caller</button>
              <button className="btn btn-outline" onClick={() => start(DEMO_NUMBER)}><Phone size={16} /> Call as demo user (PIN 1234)</button>
            </div>
          ) : (
            <>
              <p className="mt-3 h-6 text-center font-mono tracking-widest">{gather?.finish ? "•".repeat(typed.length) : typed}</p>
              <div className="mx-auto grid max-w-[16rem] grid-cols-3 gap-2">
                {KEYS.map((k) => (
                  <button key={k} className="btn btn-outline py-3 text-lg disabled:opacity-40" disabled={!gather || busy} onClick={() => press(k)}>{k}</button>
                ))}
              </div>

              {record && (
                <form className="mt-4 flex gap-2" onSubmit={sayWords}>
                  <input className="input flex-1" aria-label="What you would say" placeholder="Type what you would say…" value={words} onChange={(e) => setWords(e.target.value)} />
                  <button className="btn btn-primary">Send</button>
                </form>
              )}

              <div className="mt-4 flex justify-center gap-2">
                <button className="btn btn-ghost" onClick={() => speak(lines.slice(-3))}><Volume2 size={16} /> Replay</button>
                <button className="btn btn-ghost text-[var(--err)]" onClick={hangUp}><PhoneOff size={16} /> Hang up</button>
              </div>
            </>
          )}
        </div>
      </main>
      <GovFooter />
    </div>
  );
}
