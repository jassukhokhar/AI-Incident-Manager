import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Plus, Trash2, Loader2, FileWarning } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';

// 1. Import our API functions
import { listIncidents, createIncident, deleteIncident } from '../../api';

export default function Dashboard() {
  const [incidents, setIncidents] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isDeleting, setIsDeleting] = useState(null);
  
  // State for the "New Incident" mini-form
  const [showNewForm, setShowNewForm] = useState(false);
  const [newLog, setNewLog] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  
  const navigate = useNavigate();

  // 2. Fetch the real data on load!
  const loadData = async () => {
    try {
      const data = await listIncidents();
      // Sort so newest are at the top
      data.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
      setIncidents(data);
    } catch (err) {
      console.error("Failed to fetch incidents:", err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  // 3. Handle the Delete action
  const handleDelete = async (id) => {
    if (!window.confirm("Are you sure you want to delete this incident?")) return;
    setIsDeleting(id);
    try {
      await deleteIncident(id);
      await loadData(); // Refresh the table!
    } catch (err) {
      alert("Failed to delete: " + err.message);
    } finally {
      setIsDeleting(null);
    }
  };

  // 4. Handle New Incident Submission
  const handleCreate = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);
    try {
      // Create the incident in the backend (this also triggers the AI in the background!)
      // Defaulting the service to 'Auto-Detected' since we removed the input!
      const newInc = await createIncident('Auto-Detected', newLog);
      // Instantly navigate to the detail page to watch the AI work!
      navigate(`/dashboard/incidents/${newInc.id}`);
    } catch (err) {
      alert("Failed to create incident: " + err.message);
      setIsSubmitting(false);
    }
  };

  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }}>
      
      {/* Header Area */}
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-2xl font-bold text-brand-900">Recent Incidents</h1>
          <p className="text-brand-600">Monitor and analyze system anomalies.</p>
        </div>
        <button 
          onClick={() => setShowNewForm(!showNewForm)}
          className="bg-brand-900 hover:bg-brand-600 text-white px-5 py-2.5 rounded-xl font-medium transition-colors flex items-center gap-2 shadow-sm"
        >
          <Plus size={18} />
          {showNewForm ? 'Cancel' : 'New Incident'}
        </button>
      </div>

      {/* New Incident Mini-Form */}
      <AnimatePresence>
        {showNewForm && (
          <motion.form 
            initial={{ opacity: 0, height: 0 }} 
            animate={{ opacity: 1, height: 'auto' }} 
            exit={{ opacity: 0, height: 0 }}
            onSubmit={handleCreate}
            className="mb-8 bg-white p-6 rounded-2xl border border-brand-200 shadow-sm overflow-hidden"
          >
            <div className="flex justify-between items-center mb-4">
              <h3 className="font-bold text-lg text-brand-900 flex items-center gap-2">
                <FileWarning className="text-brand-500" size={20} />
                Report New Incident
              </h3>
              
              {/* File Upload Button (Hidden input, styled label) */}
              <div>
                <input 
                  type="file" 
                  id="log-upload" 
                  accept=".txt,.log,.json" 
                  className="hidden"
                  onChange={(e) => {
                    const file = e.target.files[0];
                    if (!file) return;
                    const reader = new FileReader();
                    reader.onload = (event) => setNewLog(event.target.result);
                    reader.readAsText(file);
                  }}
                />
                <label 
                  htmlFor="log-upload" 
                  className="cursor-pointer text-sm font-medium text-brand-600 bg-brand-50 px-4 py-2 rounded-lg hover:bg-brand-100 transition-colors"
                >
                  📄 Upload Log File
                </label>
              </div>
            </div>

            <div className="mb-4">
              <label className="block text-sm font-medium text-brand-700 mb-1">Raw Error Log</label>
              <textarea 
                required value={newLog} onChange={e => setNewLog(e.target.value)}
                placeholder="Paste the stack trace or error log here, or upload a file above..."
                className="w-full px-4 py-2 rounded-lg border border-brand-200 focus:outline-none focus:ring-2 focus:ring-brand-500 min-h-[150px] font-mono text-sm"
              />
            </div>
            
            <div className="flex justify-end">
              <button disabled={isSubmitting} className="bg-brand-500 hover:bg-brand-600 text-white px-6 py-2 rounded-lg font-medium transition-colors flex items-center gap-2">
                {isSubmitting ? <Loader2 size={16} className="animate-spin" /> : 'Run AI Diagnostics'}
              </button>
            </div>
          </motion.form>
        )}
      </AnimatePresence>

      {/* The Table Card */}
      <div className="bg-white border border-brand-100 rounded-2xl shadow-sm overflow-hidden min-h-[300px]">
        
        {isLoading ? (
          <div className="flex flex-col items-center justify-center h-[300px] text-brand-500">
            <Loader2 className="animate-spin mb-4" size={32} />
            <p>Loading incidents...</p>
          </div>
        ) : incidents.length === 0 ? (
           <div className="flex flex-col items-center justify-center h-[300px] text-brand-500">
            <p>No incidents found.</p>
          </div>
        ) : (
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-brand-50 border-b border-brand-100 text-brand-600 text-sm">
                <th className="px-6 py-4 font-medium">Service</th>
                <th className="px-6 py-4 font-medium">Owner</th>
                <th className="px-6 py-4 font-medium">Severity</th>
                <th className="px-6 py-4 font-medium">Status</th>
                <th className="px-6 py-4 font-medium">Date</th>
                <th className="px-6 py-4 font-medium text-right">Actions</th>
              </tr>
            </thead>
            
            <tbody className="divide-y divide-brand-100">
              {incidents.map((inc) => {
                const ownerName = inc.owner ? inc.owner.split('@')[0] : "System";
                return (
                <tr key={inc.id} className="hover:bg-brand-50/50 transition-colors group">
                  
                  <td className="px-6 py-4">
                    <div className="font-medium text-brand-900">{inc.service}</div>
                    <div className="text-xs text-brand-500 font-mono">INC-{inc.sequential_id.toString().padStart(4, '0')}</div>
                  </td>

                  <td className="px-6 py-4">
                    <span className="text-sm font-medium text-brand-700 capitalize">{ownerName}</span>
                  </td>
                  
                  <td className="px-6 py-4">
                    <span className={`px-2.5 py-1 rounded-full text-xs font-bold uppercase tracking-wide
                      ${inc.severity === 'CRITICAL' ? 'bg-red-100 text-red-700' : 
                        inc.severity === 'HIGH' ? 'bg-orange-100 text-orange-700' : 
                        'bg-brand-100 text-brand-700'}
                    `}>
                      {inc.severity}
                    </span>
                  </td>
                  
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-2">
                      {inc.status === 'analyzing' ? (
                        <span className="flex h-2.5 w-2.5 relative">
                          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-brand-500 opacity-75"></span>
                          <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-brand-600"></span>
                        </span>
                      ) : (
                        <span className="h-2.5 w-2.5 rounded-full bg-green-500"></span>
                      )}
                      <span className="capitalize text-sm font-medium text-brand-600">{inc.status}</span>
                    </div>
                  </td>
                  
                  <td className="px-6 py-4 text-sm text-brand-600">
                    {new Date(inc.created_at).toLocaleDateString()}
                  </td>
                  
                  <td className="px-6 py-4 text-right flex justify-end gap-3 items-center">
                    <Link 
                      to={`/dashboard/incidents/${inc.id}`}
                      className="text-brand-500 font-medium hover:text-brand-900 opacity-0 group-hover:opacity-100 transition-opacity"
                    >
                      View &rarr;
                    </Link>
                    
                    {/* The Delete Button! */}
                    <button 
                      onClick={() => handleDelete(inc.id)}
                      disabled={isDeleting === inc.id}
                      className="text-red-400 hover:text-red-600 opacity-0 group-hover:opacity-100 transition-opacity"
                    >
                      {isDeleting === inc.id ? <Loader2 size={16} className="animate-spin" /> : <Trash2 size={16} />}
                    </button>
                  </td>
                </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </motion.div>
  );
}
