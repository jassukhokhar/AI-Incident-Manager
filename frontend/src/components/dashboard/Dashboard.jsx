import React from 'react';
import { motion } from 'framer-motion';
import { Plus } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function Dashboard() {
  // Mock data until we connect to FastAPI GET /incidents
  const incidents = [
    { id: 1, service: "Payment API", severity: "HIGH", status: "resolved", date: "Oct 24, 2026" },
    { id: 2, service: "User Database", severity: "PENDING", status: "analyzing", date: "Oct 24, 2026" },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
    >
      {/* Header Area */}
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-2xl font-bold text-brand-900">Recent Incidents</h1>
          <p className="text-brand-600">Monitor and analyze system anomalies.</p>
        </div>
        <button className="bg-brand-900 hover:bg-brand-600 text-white px-5 py-2.5 rounded-xl font-medium transition-colors flex items-center gap-2 shadow-sm">
          <Plus size={18} />
          New Incident
        </button>
      </div>

      {/* The Table Card */}
      <div className="bg-white border border-brand-100 rounded-2xl shadow-sm overflow-hidden">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-brand-50 border-b border-brand-100 text-brand-600 text-sm">
              <th className="px-6 py-4 font-medium">Service</th>
              <th className="px-6 py-4 font-medium">Severity</th>
              <th className="px-6 py-4 font-medium">Status</th>
              <th className="px-6 py-4 font-medium">Date</th>
              <th className="px-6 py-4 font-medium text-right">Action</th>
            </tr>
          </thead>
          
          <tbody className="divide-y divide-brand-100">
            {incidents.map((inc) => (
              <tr key={inc.id} className="hover:bg-brand-50/50 transition-colors group">
                
                {/* Service Name & ID */}
                <td className="px-6 py-4">
                  <div className="font-medium text-brand-900">{inc.service}</div>
                  <div className="text-xs text-brand-500 font-mono">INC-{inc.id.toString().padStart(4, '0')}</div>
                </td>
                
                {/* Severity Badge */}
                <td className="px-6 py-4">
                  <span className={`px-2.5 py-1 rounded-full text-xs font-bold uppercase tracking-wide
                    ${inc.severity === 'HIGH' ? 'bg-red-100 text-red-700' : 'bg-brand-100 text-brand-700'}
                  `}>
                    {inc.severity}
                  </span>
                </td>
                
                {/* Status Indicator */}
                <td className="px-6 py-4">
                  <div className="flex items-center gap-2">
                    {inc.status === 'analyzing' ? (
                      // Pulsing animation if analyzing!
                      <span className="flex h-2.5 w-2.5 relative">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-brand-500 opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-brand-600"></span>
                      </span>
                    ) : (
                      // Solid green if resolved
                      <span className="h-2.5 w-2.5 rounded-full bg-green-500"></span>
                    )}
                    <span className="capitalize text-sm font-medium text-brand-600">{inc.status}</span>
                  </div>
                </td>
                
                <td className="px-6 py-4 text-sm text-brand-600">{inc.date}</td>
                
                {/* Link to specific incident */}
                <td className="px-6 py-4 text-right">
                  <Link 
                    to={`/dashboard/incidents/${inc.id}`}
                    className="text-brand-500 font-medium hover:text-brand-900 opacity-0 group-hover:opacity-100 transition-opacity"
                  >
                    View Report &rarr;
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </motion.div>
  );
}
