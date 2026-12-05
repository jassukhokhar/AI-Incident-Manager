import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown, Code, Database, AlertTriangle, ShieldCheck, History } from 'lucide-react';

export default function ResultCards({ analysis }) {
  // We track which card is currently expanded (null means all closed)
  const [expandedCard, setExpandedCard] = useState('root_cause');

  if (!analysis) return null;

  // Helper to safely extract strings from complex state objects
  const finalReport = analysis.final_report || {};
  const rootCause = analysis.root_cause || {};
  const monitoring = analysis.monitoring || {};
  const fixes = analysis.fixes || {};
  const recovery = analysis.recovery || {};

  // Build the rich results array dynamically based on what the agents produced
  const results = [
    {
      id: 'executive_summary',
      title: 'Executive Summary',
      icon: <Code size={20} className="text-blue-500" />,
      summary: 'High-level overview of the incident.',
      details: finalReport.executive_summary || analysis.executive_summary || "No summary provided."
    },
    {
      id: 'root_cause',
      title: 'Root Cause Analysis',
      icon: <Database size={20} className="text-red-500" />,
      summary: rootCause.confidence_score 
        ? `Identified with ${Math.round(rootCause.confidence_score * 100)}% confidence.` 
        : 'The underlying technical reason this occurred.',
      details: rootCause.primary_cause 
        ? `${rootCause.primary_cause}\n\nRelated Components: ${rootCause.related_components?.join(', ')}`
        : finalReport.root_cause || analysis.root_cause || "No root cause provided."
    },
    {
      id: 'monitoring',
      title: 'System Telemetry',
      icon: <AlertTriangle size={20} className="text-amber-500" />,
      summary: 'CPU, Memory, and correlating events.',
      details: monitoring.review_required ? "Telemetry requires review." : monitoring.correlating_events
        ? `CPU Spike Detected: ${monitoring.cpu_spike == null ? 'UNKNOWN' : monitoring.cpu_spike ? 'YES' : 'NO'}\nMemory Spike Detected: ${monitoring.memory_spike == null ? 'UNKNOWN' : monitoring.memory_spike ? 'YES' : 'NO'}\n\nCorrelating Events:\n${monitoring.correlating_events.map(e => `- ${e}`).join('\n')}`
        : "Monitoring data skipped or unavailable."
    },
    {
      id: 'fix_recommendation',
      title: 'Resolution Steps',
      icon: <ShieldCheck size={20} className="text-green-500" />,
      summary: 'Actionable steps to fix and prevent recurrence.',
      details: fixes.immediate_action 
        ? `Immediate Action: ${fixes.immediate_action}\n\nCode/Config Changes:\n${fixes.code_changes?.map(c => `- ${c}`).join('\n')}`
        : finalReport.resolution_steps ? finalReport.resolution_steps.map((step, i) => `${i + 1}. ${step}`).join('\n') : analysis.resolution_steps?.map((step, i) => `${i + 1}. ${step}`).join('\n') || "No resolution steps provided."
    },
    {
      id: 'recovery',
      title: 'Recovery & Rollback Plan',
      icon: <Database size={20} className="text-purple-500" />,
      summary: recovery.review_required || recovery.rollback_required == null ? "Rollback decision requires review." : recovery.rollback_required ? '⚠️ Rollback is REQUIRED.' : 'Safe to proceed without rollback.',
      details: recovery.step_by_step_plan 
        ? recovery.step_by_step_plan.map((step, i) => `${i + 1}. ${step}`).join('\n')
        : "Recovery plan skipped or unavailable."
    },
    {
      id: 'past_incidents',
      title: 'Correlated Incidents (RAG)',
      icon: <History size={20} className="text-indigo-500" />,
      summary: analysis.past_incidents && analysis.past_incidents.length > 0
        ? `Found ${analysis.past_incidents.length} matching historical incident(s) in database.`
        : 'No similar past incidents found.',
      details: analysis.past_incidents && analysis.past_incidents.length > 0
        ? analysis.past_incidents.map(inc => `Incident #${String(inc.id).padStart(4, '0')}`).join('\n\n---\n\n')
        : "No matching historical incidents detected in database."
    }
  ];

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.2 }}
      className="mt-8 space-y-4"
    >
      <h2 className="text-2xl font-bold text-brand-900 mb-6">Final AI Report</h2>

      {results.map((result) => {
        const isExpanded = expandedCard === result.id;

        return (
          <div 
            key={result.id} 
            className="bg-white border border-brand-100 rounded-xl shadow-sm overflow-hidden transition-all"
          >
            {/* Card Header (Clickable) */}
            <button 
              onClick={() => setExpandedCard(isExpanded ? null : result.id)}
              className="w-full flex items-center justify-between p-5 hover:bg-brand-50/50 transition-colors text-left"
            >
              <div className="flex items-center gap-4">
                <div className="w-10 h-10 rounded-full bg-brand-50 flex items-center justify-center border border-brand-100">
                  {result.icon}
                </div>
                <div>
                  <h3 className="font-bold text-brand-900">{result.title}</h3>
                  <p className="text-sm text-brand-600">{result.summary}</p>
                </div>
              </div>
              <ChevronDown 
                className={`text-brand-500 transition-transform duration-300 ${isExpanded ? 'rotate-180' : ''}`} 
              />
            </button>

            {/* Card Body (Expandable) */}
            <AnimatePresence>
              {isExpanded && (
                <motion.div
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: 'auto', opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  className="border-t border-brand-100 bg-brand-950 text-brand-50 font-mono text-sm"
                >
                  <div className="p-5 whitespace-pre-wrap">
                    {result.details}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        )
      })}
    </motion.div>
  );
}
