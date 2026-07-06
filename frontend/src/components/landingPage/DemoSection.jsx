import React from 'react';
import { motion } from 'framer-motion';
import { Terminal, Bot, CheckCircle } from 'lucide-react';

export default function DemoSection() {
  return (
    <div id="demo" className="mt-32 w-full max-w-5xl">
      <div className="text-center mb-12">
        <h2 className="text-3xl font-bold text-brand-900 mb-4">See it in action</h2>
        <p className="text-brand-600">Our agents work in parallel to resolve issues in seconds.</p>
      </div>

      {/* Mock UI Window */}
      <motion.div 
        className="bg-white rounded-2xl shadow-xl border border-brand-100 overflow-hidden flex flex-col md:flex-row"
        initial={{ opacity: 0, y: 40 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true, margin: "-100px" }}
        transition={{ duration: 0.8 }}
      >
        {/* Left Side: Raw Logs */}
        <div className="bg-brand-950 text-brand-50 p-6 md:w-1/2 font-mono text-sm leading-relaxed overflow-hidden relative">
          <div className="flex items-center gap-2 text-brand-500 mb-4 pb-2 border-b border-brand-900">
            <Terminal size={16} />
            <span>production.log</span>
          </div>
          <p className="opacity-50">[14:32:01] INFO: Service API starting up...</p>
          <p className="opacity-50">[14:32:05] INFO: Connecting to database...</p>
          <p className="text-red-400 mt-4">[14:45:12] FATAL: psycopg2.OperationalError</p>
          <p className="text-red-300">FATAL: remaining connection slots are reserved</p>
          <p className="text-red-300">    at app.db.connect (main.py:42)</p>
          <p className="text-red-300">    at app.routes.get_user (users.py:18)</p>
          
          {/* Animated Scanning Line overlay */}
          <motion.div 
            className="absolute top-0 left-0 w-full h-1 bg-brand-500/50 shadow-[0_0_15px_rgba(100,116,139,0.5)]"
            animate={{ top: ["0%", "100%", "0%"] }}
            transition={{ duration: 4, repeat: Infinity, ease: "linear" }}
          />
        </div>

        {/* Right Side: AI Pipeline */}
        <div className="p-8 md:w-1/2 bg-brand-50">
          <h3 className="font-bold text-brand-900 mb-6 flex items-center gap-2">
            <Bot size={20} className="text-brand-500" />
            AI Agents Dispatched
          </h3>
          
          <div className="space-y-4">
            <div className="flex items-center gap-3 p-3 bg-white rounded-lg border border-brand-100 shadow-sm">
              <CheckCircle className="text-green-500" size={18} />
              <div className="text-sm">
                <p className="font-semibold text-brand-900">Log Analyzer</p>
                <p className="text-brand-600 text-xs">Extracted stack trace and error codes.</p>
              </div>
            </div>
            
            <div className="flex items-center gap-3 p-3 bg-white rounded-lg border border-brand-100 shadow-sm">
              <CheckCircle className="text-green-500" size={18} />
              <div className="text-sm">
                <p className="font-semibold text-brand-900">Root Cause Agent</p>
                <p className="text-brand-600 text-xs">Identified DB connection pool exhaustion.</p>
              </div>
            </div>

            <motion.div 
              className="flex items-center gap-3 p-3 bg-white rounded-lg border border-brand-100 shadow-sm opacity-50"
              animate={{ opacity: [0.5, 1, 0.5] }}
              transition={{ duration: 2, repeat: Infinity }}
            >
              <div className="w-4 h-4 rounded-full border-2 border-brand-500 border-t-transparent animate-spin ml-0.5" />
              <div className="text-sm">
                <p className="font-semibold text-brand-900">Fix Recommendation Agent</p>
                <p className="text-brand-600 text-xs">Generating pgBouncer config changes...</p>
              </div>
            </motion.div>
          </div>
        </div>
      </motion.div>
    </div>
  );
}
