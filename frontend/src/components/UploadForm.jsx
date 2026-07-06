import { useState } from "react";
import { createIncident } from "../api";

const inputCls =
  "w-full rounded-lg border border-slate-700 bg-slate-800 px-3 py-2.5 text-sm text-slate-100 outline-none placeholder:text-slate-500 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/30";

const UploadForm = ({ onCreated }) => {
  const [service, setService] = useState("");
  const [rawLog, setRawLog] = useState("");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState(null);

  const handleFile = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => setRawLog(reader.result);
    reader.readAsText(file);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setMsg(null);
    try {
      const inc = await createIncident(service, rawLog);
      setMsg({ ok: true, text: `Created incident #${inc.id} — severity ${inc.severity}` });
      setService("");
      setRawLog("");
      onCreated();
    } catch (err) {
      setMsg({ ok: false, text: err.message });
    } finally {
      setBusy(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="mb-6 rounded-2xl border border-slate-800 bg-slate-900 p-6 shadow-xl">
      <h2 className="mb-4 text-xs font-semibold uppercase tracking-wider text-slate-400">New incident</h2>

      <div className="space-y-4">
        <div>
          <label className="mb-1.5 block text-sm text-slate-400">Service</label>
          <input type="text" value={service} onChange={(e) => setService(e.target.value)} placeholder="auth-api" className={inputCls} />
        </div>

        <div>
          <label className="mb-1.5 block text-sm text-slate-400">Log file</label>
          <input
            type="file"
            accept=".log,.txt"
            onChange={handleFile}
            className="text-sm text-slate-400 file:mr-3 file:rounded-lg file:border file:border-slate-700 file:bg-slate-800 file:px-3 file:py-2 file:text-sm file:text-slate-200 hover:file:border-indigo-500"
          />
        </div>

        <div>
          <label className="mb-1.5 block text-sm text-slate-400">Or paste logs</label>
          <textarea
            value={rawLog}
            onChange={(e) => setRawLog(e.target.value)}
            placeholder="ERROR [auth-api] DB connection refused"
            rows={6}
            className={`${inputCls} resize-y font-mono text-xs`}
          />
        </div>

        <button
          type="submit"
          disabled={busy || !service || !rawLog}
          className="rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-500 active:translate-y-px disabled:cursor-not-allowed disabled:opacity-50"
        >
          {busy ? "Analyzing…" : "Submit incident"}
        </button>

        {msg && <p className={`text-sm ${msg.ok ? "text-green-400" : "text-red-400"}`}>{msg.ok ? "✅ " : "❌ "}{msg.text}</p>}
      </div>
    </form>
  );
};

export default UploadForm;
