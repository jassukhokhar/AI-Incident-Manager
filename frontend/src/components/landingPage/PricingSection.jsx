import React from 'react';
import { motion } from 'framer-motion';
import { Check } from 'lucide-react';

export default function PricingSection() {
  return (
    <div id="pricing" className="mt-32 w-full max-w-5xl mb-32">
      <div className="text-center mb-12">
        <h2 className="text-3xl font-bold text-brand-900 mb-4">Simple, transparent pricing</h2>
        <p className="text-brand-600">Start for free. Upgrade when your team grows.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-4xl mx-auto">
        
        {/* Free Plan */}
        <div className="bg-white p-8 rounded-3xl shadow-sm border border-brand-100 flex flex-col relative opacity-80">
          <div className="absolute top-0 right-0 bg-brand-100 text-brand-600 px-3 py-1 rounded-bl-xl rounded-tr-3xl text-xs font-bold uppercase tracking-wider">
            Coming Soon
          </div>
          <h3 className="text-xl font-bold text-brand-900 mb-2">Developer</h3>
          <div className="flex items-baseline gap-1 mb-6">
            <span className="text-4xl font-extrabold text-brand-900">$0</span>
            <span className="text-brand-600 font-medium">/month</span>
          </div>
          <ul className="space-y-4 mb-8 flex-1">
            <li className="flex items-center gap-3 text-brand-600"><Check size={18} className="text-green-500" /> Up to 50 incidents/mo</li>
            <li className="flex items-center gap-3 text-brand-600"><Check size={18} className="text-green-500" /> Standard AI Diagnostics</li>
            <li className="flex items-center gap-3 text-brand-600"><Check size={18} className="text-green-500" /> 7-day log retention</li>
          </ul>
          <button className="w-full bg-brand-50 text-brand-900 py-3 rounded-xl font-medium cursor-not-allowed">
            Current Plan
          </button>
        </div>

        {/* Pro Plan */}
        <div className="bg-brand-950 p-8 rounded-3xl shadow-xl border border-brand-900 flex flex-col relative scale-105">
          <div className="absolute top-0 right-0 bg-brand-500 text-white px-3 py-1 rounded-bl-xl rounded-tr-3xl text-xs font-bold uppercase tracking-wider shadow-sm">
            Coming Soon
          </div>
          <h3 className="text-xl font-bold text-white mb-2">Pro Team</h3>
          <div className="flex items-baseline gap-1 mb-6">
            <span className="text-4xl font-extrabold text-white">$49</span>
            <span className="text-brand-100 font-medium">/user/month</span>
          </div>
          <ul className="space-y-4 mb-8 flex-1">
            <li className="flex items-center gap-3 text-brand-100"><Check size={18} className="text-brand-500" /> Unlimited incidents</li>
            <li className="flex items-center gap-3 text-brand-100"><Check size={18} className="text-brand-500" /> Full Multi-Agent AI capabilities</li>
            <li className="flex items-center gap-3 text-brand-100"><Check size={18} className="text-brand-500" /> Historical RAG Search</li>
            <li className="flex items-center gap-3 text-brand-100"><Check size={18} className="text-brand-500" /> Slack & PagerDuty Integration</li>
          </ul>
          <button className="w-full bg-brand-500 hover:bg-brand-400 text-white py-3 rounded-xl font-medium transition-colors cursor-not-allowed shadow-[0_0_15px_rgba(20,184,166,0.3)]">
            Join Waitlist
          </button>
        </div>

      </div>
    </div>
  );
}
