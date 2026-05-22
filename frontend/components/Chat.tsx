'use client';
import { useState } from 'react';
import { sendMessage, confirm, uploadFile } from '../lib/api';

type Msg = { role: 'user' | 'assistant'; text: string; status?: string; sources?: any[]; token?: string };

export default function Chat() {
  const [sessionId] = useState(() => crypto.randomUUID());
  const [messages, setMessages] = useState<Msg[]>([]);
  const [input, setInput] = useState('');
  const [pendingToken, setPendingToken] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    setBusy(true);
    try {
      const result = await uploadFile(file);
      setMessages(m => [...m, { role: 'assistant', text: `Indexed ${result.chunks_indexed} chunks from ${result.filename}.` }]);
    } catch (err: any) {
      setMessages(m => [...m, { role: 'assistant', text: `Upload failed: ${err.message}` }]);
    } finally { setBusy(false); }
  }

  async function ask(text?: string) {
    const msg = text || input;
    if (!msg.trim()) return;
    setInput(''); setBusy(true);
    setMessages(m => [...m, { role: 'user', text: msg }]);
    try {
      const data = await sendMessage(sessionId, msg);
      setPendingToken(data.validation_token);
      setMessages(m => [...m, { role: 'assistant', text: data.assistant_message, status: data.status, sources: data.sources, token: data.validation_token }]);
    } finally { setBusy(false); }
  }

  async function approve() {
    if (!pendingToken) return;
    setBusy(true);
    try {
      const data = await confirm(sessionId, pendingToken, true);
      setPendingToken(null);
      setMessages(m => [...m, { role: 'user', text: 'confirm' }, { role: 'assistant', text: data.assistant_message, status: data.status, sources: data.sources }]);
    } finally { setBusy(false); }
  }

  return <div className="max-w-5xl mx-auto p-6">
    <div className="rounded-2xl bg-white shadow p-6 mb-4">
      <h1 className="text-2xl font-bold">Oilfield Two-Way Validation Agent</h1>
      <p className="text-slate-600 mt-2">Upload SEG/Open Data notes, PDFs, CSVs, or logs. The agent validates its interpretation before answering.</p>
      <input className="mt-4" type="file" accept=".pdf,.txt,.md,.log,.csv" onChange={onUpload} />
    </div>

    <div className="rounded-2xl bg-white shadow p-4 min-h-[420px] space-y-4">
      {messages.map((m, i) => <div key={i} className={m.role === 'user' ? 'text-right' : 'text-left'}>
        <div className={`inline-block rounded-2xl px-4 py-3 max-w-[85%] whitespace-pre-wrap ${m.role === 'user' ? 'bg-blue-600 text-white' : 'bg-slate-100 text-slate-900'}`}>{m.text}</div>
        {m.sources?.length ? <details className="mt-2 text-xs text-slate-500"><summary>Sources</summary><pre>{JSON.stringify(m.sources, null, 2)}</pre></details> : null}
      </div>)}
      {busy && <p className="text-slate-500">Working...</p>}
    </div>

    {pendingToken && <div className="my-3 rounded-xl bg-amber-50 border border-amber-200 p-3">
      <p className="font-medium">Validation required</p>
      <button onClick={approve} className="mt-2 rounded-lg bg-green-700 text-white px-4 py-2">Confirm and answer</button>
    </div>}

    <div className="flex gap-2 mt-4">
      <input value={input} onChange={e => setInput(e.target.value)} onKeyDown={e => e.key === 'Enter' && ask()} className="flex-1 rounded-xl border p-3" placeholder="Ask about seismic data, drilling reports, velocity models..." />
      <button onClick={() => ask()} className="rounded-xl bg-slate-900 text-white px-5">Send</button>
    </div>
  </div>
}
