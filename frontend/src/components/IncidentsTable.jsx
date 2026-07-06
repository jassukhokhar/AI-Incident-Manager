import { useState, useEffect } from "react";
import { listIncidents } from "../api";
import Badge from "./Badge";

const IncidentsTable = ({ refreshKey,onSelect }) => {
  const [rows, setRows] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    listIncidents().then(setRows).catch((e) => setError(e.message));
  }, [refreshKey]);

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6 shadow-xl">
      <h2 className="mb-4 text-xs font-semibold uppercase tracking-wider text-slate-400">Incidents</h2>

      {error && <p className="text-sm text-red-400">❌ {error}</p>}
      {!error && rows.length === 0 && (
        <p className="py-8 text-center text-sm text-slate-500">No incidents yet — submit one above.</p>
      )}

      {rows.length > 0 && (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-800 text-left text-xs uppercase tracking-wide text-slate-500">
                <th className="px-3 py-2.5">ID</th>
                <th className="px-3 py-2.5">Service</th>
                <th className="px-3 py-2.5">Severity</th>
                <th className="px-3 py-2.5">Status</th>
                <th className="px-3 py-2.5">Created</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.id} onClick={()=>onSelect(r.id)} className="cursor-pointer border-b border-slate-800 last:border-0 hover:bg-slate-800/50">
                  <td className="px-3 py-3 font-mono text-slate-500">#{r.id}</td>
                  <td className="px-3 py-3 text-slate-200">{r.service}</td>
                  <td className="px-3 py-3"><Badge label={r.severity} /></td>
                  <td className="px-3 py-3"><Badge label={r.status} plain /></td>
                  <td className="px-3 py-3 font-mono text-xs text-slate-500">{new Date(r.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default IncidentsTable;
