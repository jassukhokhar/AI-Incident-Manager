import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import { CheckCircle, CircleDashed, Loader2, AlertTriangle, Activity, FileText } from 'lucide-react';
import ResultCards from './ResultCards';
import { getIncident, reviewMemory, authHeaders, API } from '../../api';

// The exact 7 agents we built in the backend graph
const AGENT_SEQUENCE = [
    'log_analyzer', 'root_cause', 'monitoring',
    'severity', 'fix', 'recovery', 'report'
];

export default function IncidentDetail() {
    const { id } = useParams();

    const [incident, setIncident] = useState(null);
    const [savingReview, setSavingReview] = useState(false);
    const [reviewError, setReviewError] = useState('');
    async function changeApproval() {
        setSavingReview(true);
        setReviewError('');
        try {
            const result = await reviewMemory(id, !incident.memory_approved);
            setIncident(current => current?.id === incident.id ? { ...current, ...result } : current);
        } catch (error) {
            setReviewError(error.message);
        } finally {
            setSavingReview(false);
        }
    }
    const [pipelineState, setPipelineState] = useState({
        status: 'analyzing', // 'analyzing' or 'completed'
        completedAgents: [],
        currentAgent: 'log_analyzer'
    });

    // 1. Fetch the incident data (Status, Service, Date)
    useEffect(() => {
        getIncident(id).then(data => {
            setIncident(data);
            // If it's already resolved in the DB, skip the animation
            if (data.analysis || data.status === 'resolved' || data.status === 'failed') {
                setPipelineState({
                    status: data.status === 'failed' ? 'failed' : 'completed',
                    completedAgents: data.status === 'failed' ? [] : AGENT_SEQUENCE,
                    currentAgent: null
                });
            }
        }).catch(err => console.error("Failed to load incident", err));
    }, [id]);

  // 2. Custom SSE Reader using fetch() with robust buffering
  useEffect(() => {
    if (pipelineState.status === 'completed' || pipelineState.status === 'failed') return;

    let reader;
    const startStream = async () => {
      const headers = await authHeaders();
      const response = await fetch(`${API}/incidents/${id}/stream`, { headers });
      
      reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");
      
      // We use a buffer to hold partial network chunks!
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        
        // Append the new chunk to our ongoing buffer
        buffer += decoder.decode(value, { stream: true });
        
        // SSE events always end with double newlines
        const messages = buffer.split("\n\n");
        
        // The last element in the array might be an incomplete chunk,
        // so we pop it off and put it back into the buffer for the next loop.
        buffer = messages.pop();
        
        for (const message of messages) {
          if (!message.trim()) continue;
          
          // Find the exact line containing our JSON data
          const dataLine = message.split("\n").find(line => line.startsWith("data: "));
          if (!dataLine) continue;
          
          const jsonStr = dataLine.substring(6).trim();
          if (!jsonStr) continue;
          
          try {
            const data = JSON.parse(jsonStr);
            
            if (data.status === "COMPLETED") {
              setPipelineState({
                status: 'completed',
                completedAgents: AGENT_SEQUENCE,
                currentAgent: null
              });
              const updatedIncident = await getIncident(id);
              setIncident(updatedIncident);
              break;
            } else if (data.status === "FAILED") {
              setPipelineState({
                status: 'failed',
                completedAgents: [],
                currentAgent: null
              });
              const updatedIncident = await getIncident(id);
              setIncident(updatedIncident);
              break;
            } else if (data.agent) {
              // Ignore internal LangGraph routing events
              if (data.agent === "supervisor") continue; 
              
              setPipelineState(prev => {
                const newCompleted = [...prev.completedAgents];
                const currentAgentIndex = AGENT_SEQUENCE.indexOf(data.agent);
                
                // If the AI supervisor dynamically skips an agent (e.g., skips monitoring), 
                // we want to visually check off the skipped agents so there are no awkward dashed circles.
                for (let i = 0; i <= currentAgentIndex; i++) {
                  if (!newCompleted.includes(AGENT_SEQUENCE[i])) {
                    newCompleted.push(AGENT_SEQUENCE[i]);
                  }
                }
                
                const nextAgent = AGENT_SEQUENCE[currentAgentIndex + 1] || null;
                
                return {
                  ...prev,
                  completedAgents: newCompleted,
                  currentAgent: nextAgent
                };
              });
            }
          } catch (e) {
            console.error("Parse error on chunk:", jsonStr);
          }
        }
      }
    };

    startStream();
    return () => {
      if (reader) reader.cancel();
    };
  }, [id, pipelineState.status]);


    // UI Definition for ALL 7 Agents
    const agents = [
        { id: 'log_analyzer', name: 'Log Analyzer', desc: 'Parses raw logs and extracts stack traces.' },
        { id: 'root_cause', name: 'Root Cause Agent', desc: 'Searches vector DB for historical matches.' },
        { id: 'monitoring', name: 'Metrics Correlation', desc: 'Checks Prometheus/Grafana for CPU/Memory spikes.' },
        { id: 'severity', name: 'Severity Assessor', desc: 'Calculates blast radius (Critical, High, etc).' },
        { id: 'fix', name: 'Fix Recommendation', desc: 'Proposes actionable code remediation.' },
        { id: 'recovery', name: 'Recovery Planner', desc: 'Generates step-by-step rollback deployment plan.' },
        { id: 'report', name: 'Report Generator', desc: 'Synthesizes the executive post-mortem.' },
    ];

    if (!incident) return <div className="p-12 text-center text-brand-500 animate-pulse">Loading...</div>;

    return (
        <div className="max-w-4xl mx-auto pb-12">
            {/* Header */}
            <div className="mb-8 border-b border-brand-100 pb-6">
                <div className="flex items-center gap-3 mb-2">
                    <h1 className="text-3xl font-bold text-brand-900">Incident #{incident.sequential_id.toString().padStart(4, '0')}</h1>
                    {pipelineState.status === 'analyzing' ? (
                        <span className="bg-brand-100 text-brand-700 px-3 py-1 rounded-full text-xs font-bold uppercase flex items-center gap-2">
                            <Loader2 size={12} className="animate-spin" /> Analyzing
                        </span>
                    ) : pipelineState.status === 'failed' ? (
                        <span className="bg-red-100 text-red-700 px-3 py-1 rounded-full text-xs font-bold uppercase flex items-center gap-2">
                            <AlertTriangle size={12} /> Failed
                        </span>
                    ) : (
                        <span className="bg-green-100 text-green-700 px-3 py-1 rounded-full text-xs font-bold uppercase">
                            Resolved
                        </span>
                    )}
                </div>
                <p className="text-brand-600">{incident.service} • Triggered {new Date(incident.created_at).toLocaleDateString()}</p>
            </div>

            {/* Pipeline Container */}
            <div className="bg-white rounded-2xl shadow-sm border border-brand-100 p-8 mb-8">
                <h2 className="text-xl font-bold text-brand-900 mb-8">AI Diagnostics Pipeline</h2>
                <div className="space-y-6 relative">
                    <div className="absolute left-6 top-6 bottom-6 w-0.5 bg-brand-100 z-0"></div>
                    {agents.map((agent) => {
                        const isCompleted = pipelineState.completedAgents.includes(agent.id);
                        const isCurrent = pipelineState.currentAgent === agent.id;
                        const isPending = !isCompleted && !isCurrent;

                        return (
                            <div key={agent.id} className="relative z-10 flex gap-6">
                                <div className="mt-1">
                                    {isCompleted && (
                                        <motion.div initial={{ scale: 0 }} animate={{ scale: 1 }}>
                                            <CheckCircle className="text-green-500 bg-white" size={32} />
                                        </motion.div>
                                    )}
                                    {isCurrent && (
                                        <motion.div
                                            animate={{ opacity: [0.5, 1, 0.5] }}
                                            transition={{ repeat: Infinity, duration: 1.5 }}
                                            className="w-8 h-8 rounded-full border-4 border-brand-500 border-t-transparent animate-spin bg-white"
                                        />
                                    )}
                                    {isPending && (
                                        <CircleDashed className="text-brand-100 bg-white" size={32} />
                                    )}
                                </div>
                                <div className={`flex-1 p-4 rounded-xl border transition-all duration-500 ${isCurrent ? 'bg-brand-50 border-brand-300 shadow-sm' :
                                        isCompleted ? 'bg-white border-brand-100 opacity-70' :
                                            'bg-white border-transparent opacity-30'
                                    }`}>
                                    <h3 className={`font-bold text-lg ${isCurrent ? 'text-brand-900' : 'text-brand-600'}`}>
                                        {agent.name}
                                    </h3>
                                    <p className="text-sm text-brand-500 mt-1">{agent.desc}</p>
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>

            {/* Show Results ONLY if pipeline is completed (We will wire ResultCards next!) */}
            {pipelineState.status === 'completed' && incident.analysis && (
                <div className="space-y-12">
                    {/* Executive Report Section */}
                    <motion.div 
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="bg-white rounded-3xl shadow-xl shadow-brand-900/5 border border-brand-100 overflow-hidden"
                    >
                        <div className="bg-gradient-to-r from-brand-950 to-brand-900 p-8 text-white flex flex-col md:flex-row md:justify-between md:items-center gap-6">
                           <div>
                             <h2 className="text-2xl font-bold flex items-center gap-3">
                                 <FileText className="text-brand-400" /> Executive Post-Mortem
                             </h2>
                             <p className="text-brand-200 mt-2 text-sm max-w-md">Comprehensive AI-generated analysis detailing the incident's impact, root cause, and severity.</p>
                           </div>
                           
                           {/* Quick Stats */}
                           <div className="flex items-center gap-6 bg-black/20 p-5 rounded-2xl backdrop-blur-sm border border-white/10 shrink-0">
                               <div className="flex flex-col items-center px-4 border-r border-white/20">
                                   <span className="text-brand-200 text-xs font-semibold uppercase tracking-wider mb-2">Severity</span>
                                   {incident.analysis.severity?.severity_level === 'CRITICAL' ? (
                                        <span className="text-red-400 font-bold text-xl flex items-center gap-2"><AlertTriangle size={20}/> CRITICAL</span>
                                   ) : incident.analysis.severity?.severity_level === 'HIGH' ? (
                                        <span className="text-orange-400 font-bold text-xl flex items-center gap-2"><AlertTriangle size={20}/> HIGH</span>
                                   ) : (
                                        <span className="text-yellow-400 font-bold text-xl">{incident.analysis.severity?.severity_level || 'UNKNOWN'}</span>
                                   )}
                               </div>
                               <div className="flex flex-col items-center px-4">
                                   <span className="text-brand-200 text-xs font-semibold uppercase tracking-wider mb-2">AI Confidence</span>
                                   <div className="flex items-center gap-3">
                                      <span className="text-green-400 font-bold text-2xl">
                                         {Math.round((incident.analysis.root_cause?.confidence_score || 0) * 100)}%
                                      </span>
                                      <div className="w-24 h-2 bg-white/20 rounded-full overflow-hidden">
                                         <motion.div 
                                            initial={{ width: 0 }}
                                            animate={{ width: `${(incident.analysis.root_cause?.confidence_score || 0) * 100}%` }}
                                            transition={{ duration: 1.5, ease: "easeOut" }}
                                            className="h-full bg-green-400 rounded-full"
                                         />
                                      </div>
                                   </div>
                               </div>
                           </div>
                        </div>

                        <div className="p-8 prose prose-brand max-w-none text-brand-800 leading-relaxed">
                            <h3 className="text-xl font-bold text-brand-900 mb-4 flex items-center gap-2">
                                <Activity className="text-brand-500" size={20} /> 
                                Incident Summary
                            </h3>
                            <p className="mb-10 whitespace-pre-wrap text-lg bg-brand-50/50 p-6 rounded-2xl border border-brand-100">
                                {incident.analysis.final_report?.executive_summary || "No executive summary available."}
                            </p>

                            <h3 className="text-xl font-bold text-brand-900 mb-4 flex items-center gap-2">
                                <CheckCircle className="text-green-500" size={20} /> 
                                Detailed Root Cause
                            </h3>
                            <p className="whitespace-pre-wrap text-lg leading-loose">
                                {incident.analysis.final_report?.root_cause || "No detailed root cause available."}
                            </p>
                        </div>
                    </motion.div>

                    {/* Original Technical Deep Dive Cards */}
                    <section className="bg-white rounded-xl p-6 border border-brand-100">
                        {incident.analysis.final_report?.review_required && <p className="mb-3">This report needs operator review. Only verified findings are shown in the summary.</p>}
                        {incident.analysis.severity && (
                            <p className="mb-3"><strong>Severity: </strong>
                                {incident.analysis.severity.review_required
                                    ? incident.analysis.severity.review_reason || 'Impact requires operator review.'
                                    : [incident.analysis.severity.severity_level, incident.analysis.severity.blast_radius].filter(Boolean).join(' — ')}
                            </p>
                        )}
                        <details>
                            <summary>Review source lines and citations</summary>
                            <pre className="overflow-auto max-h-80 whitespace-pre-wrap">{(incident.raw_log || '').split(/\r?\n/).map((line, i) => `${i + 1}  ${line}`).join('\n')}</pre>
                            {Object.entries(incident.analysis).filter(([, stage]) => Array.isArray(stage?.evidence_lines)).map(([name, stage]) => (
                                <p key={name}>{name.replaceAll('_', ' ')} — {stage.evidence_lines.join(', ') || 'Review required'}</p>
                            ))}
                        </details>
                        {incident.can_review_memory && incident.analysis.final_report?.review_required === false && (
                            <button type="button" className="mt-4 underline" disabled={savingReview} onClick={changeApproval}>
                                {incident.memory_approved ? 'Withdraw from incident memory' : 'Approve reviewed report for reuse'}
                            </button>
                        )}
                        {reviewError && <p role="alert">{reviewError}</p>}
                    </section>
                    <div>
                        <h2 className="text-2xl font-bold text-brand-900 mb-6 flex items-center gap-2">
                            Technical Deep Dive
                        </h2>
                        <ResultCards analysis={incident.analysis} />
                    </div>
                </div>
            )}
        </div>
    );
}
