const STYLES = {
  critical: "bg-red-500/10 text-red-400 border-red-500/30",
  high:     "bg-orange-500/10 text-orange-400 border-orange-500/30",
  medium:   "bg-yellow-500/10 text-yellow-400 border-yellow-500/30",
  low:      "bg-green-500/10 text-green-400 border-green-500/30",
};

const Badge = ({ label, plain = false }) => {
  const key = (label || "").toLowerCase();
  const color = plain
    ? "bg-slate-800 text-slate-400 border-slate-700"
    : STYLES[key] || "bg-slate-800 text-slate-400 border-slate-700";

  return (
    <span className={`inline-block rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize ${color}`}>
      {label}
    </span>
  );
};

export default Badge;
