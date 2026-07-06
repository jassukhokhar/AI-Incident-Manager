import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown, Code, Database, AlertTriangle, ShieldCheck } from 'lucide-react';

export default function ResultCards() {
  // We track which card is currently expanded (null means all closed)
  const [expandedCard, setExpandedCard] = useState('root_cause');

  // Mock data of what our FastAPI backend will eventually return
  const results = [
    {
      id: 'log_analyzer',
      title: 'Log Analysis',
      icon: <Code size={20} className="text-blue-500" />,
      summary: 'Found 3 critical exceptions in the Payment Gateway.',
      details: 'Stack Trace:\nTypeError: Cannot read properties of undefined (reading "charge")\n  at PaymentGateway.process (/src/services/payment.js:42:15)'
    },
    {
      id: 'root_cause',
      title: 'Root Cause Identified',
      icon: <Database size={20} className="text-red-500" />,
      summary: 'Database connection pool exhausted during high load.',
      details: 'The payment service attempted to open a 101st connection, but the PostgreSQL max_connections is set to 100. This caused a cascading timeout.'
    },
    {
      id: 'fix_recommendation',
      title: 'Recommended Fix',
      icon: <ShieldCheck size={20} className="text-green-500" />,
      summary: 'Increase max_connections and implement PgBouncer.',
      details: '1. Update postgresql.conf: max_connections = 200\n2. Deploy PgBouncer sidecar to handle connection pooling at the pod level.'
    }
  ];

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.2 }}
      className="mt-8 space-y-4"
    >
      <h2 className="text-2xl font-bold text-brand-900 mb-6">Executive Summary</h2>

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
