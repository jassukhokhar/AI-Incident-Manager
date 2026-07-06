import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import { CheckCircle, CircleDashed, Loader2 } from 'lucide-react';

import ResultCards from './ResultCards';


export default function IncidentDetail() {
  const { id } = useParams(); // Gets the ID from the URL (e.g. /dashboard/incidents/1)
  
  // State to track our agents
  const [pipelineState, setPipelineState] = useState({
    status: 'analyzing', // 'analyzing' or 'completed'
    completedAgents: [],
    currentAgent: 'log_analyzer'
  });

  // MOCK SSE STREAM: We simulate the backend streaming data every 2 seconds
  useEffect(() => {
    // The exact 7 agents we built in Phase 2
    const sequence = [
      'log_analyzer', 
      'monitoring',
      'root_cause', 
      'severity_assessment',
      'fix_recommendation', 
      'recovery_planner',
      'report'
    ];
    let currentIndex = 0;

    const interval = setInterval(() => {
      setPipelineState(prev => {
        // If we finished the sequence
        if (currentIndex >= sequence.length) {
          clearInterval(interval);
          return { ...prev, status: 'completed', currentAgent: null };
        }

        // Properly update completed agents and set the next one
        const updatedCompleted = [...prev.completedAgents, sequence[currentIndex]];
        const nextAgent = sequence[currentIndex + 1] || null;
        
        currentIndex++;
        return {
          status: 'analyzing',
          completedAgents: updatedCompleted,
          currentAgent: nextAgent
        };
      });
    }, 1500); // Trigger every 1.5 seconds

    return () => clearInterval(interval);
  }, []);


  // UI Definition for ALL 7 Agents
  const agents = [
    { id: 'log_analyzer', name: 'Log Analyzer', desc: 'Parses raw logs and extracts stack traces.' },
    { id: 'monitoring', name: 'Metrics Correlation', desc: 'Checks Prometheus/Grafana for CPU/Memory spikes.' },
    { id: 'root_cause', name: 'Root Cause Agent', desc: 'Searches vector DB for historical matches.' },
    { id: 'severity_assessment', name: 'Severity Assessor', desc: 'Calculates blast radius (Critical, High, etc).' },
    { id: 'fix_recommendation', name: 'Fix Recommendation', desc: 'Proposes actionable code remediation.' },
    { id: 'recovery_planner', name: 'Recovery Planner', desc: 'Generates step-by-step rollback deployment plan.' },
    { id: 'report', name: 'Report Generator', desc: 'Synthesizes the executive post-mortem.' },
  ];


  return (
    <div className="max-w-4xl mx-auto pb-12">
      {/* Header */}
      <div className="mb-8 border-b border-brand-100 pb-6">
        <div className="flex items-center gap-3 mb-2">
          <h1 className="text-3xl font-bold text-brand-900">Incident #{id}</h1>
          {pipelineState.status === 'analyzing' ? (
            <span className="bg-brand-100 text-brand-700 px-3 py-1 rounded-full text-xs font-bold uppercase flex items-center gap-2">
              <Loader2 size={12} className="animate-spin" /> Analyzing
            </span>
          ) : (
            <span className="bg-green-100 text-green-700 px-3 py-1 rounded-full text-xs font-bold uppercase">
              Resolved
            </span>
          )}
        </div>
        <p className="text-brand-600">Payment API • Triggered Oct 24, 2026</p>
      </div>

      {/* Pipeline Container */}
      <div className="bg-white rounded-2xl shadow-sm border border-brand-100 p-8">
        <h2 className="text-xl font-bold text-brand-900 mb-8">AI Diagnostics Pipeline</h2>
        
        <div className="space-y-6 relative">
          
          {/* A vertical line connecting the nodes */}
          <div className="absolute left-6 top-6 bottom-6 w-0.5 bg-brand-100 z-0"></div>

          {agents.map((agent, index) => {
            const isCompleted = pipelineState.completedAgents.includes(agent.id);
            const isCurrent = pipelineState.currentAgent === agent.id;
            const isPending = !isCompleted && !isCurrent;

            return (
              <div key={agent.id} className="relative z-10 flex gap-6">
                
                {/* The Node Icon */}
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

                {/* The Node Content */}
                <div className={`flex-1 p-4 rounded-xl border transition-all duration-500 ${
                  isCurrent ? 'bg-brand-50 border-brand-300 shadow-sm' : 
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
    {/* Show Results ONLY if pipeline is completed */}
      {pipelineState.status === 'completed' && (
        <ResultCards />
      )}

    </div>
  );
}
