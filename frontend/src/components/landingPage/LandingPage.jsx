import React from 'react';
import { motion } from 'framer-motion';
import { ShieldAlert, Zap, ServerCrash, BrainCircuit, Lock, Network } from 'lucide-react'; // Import new icons
import Hero from './Hero';
import FeatureCard from './FeatureCard';
import Navbar from './Navbar';
import DemoSection from './DemoSection';
import PricingSection from './PricingSection'; // Import Pricing

export default function LandingPage() {
  return (
    <>
      <Navbar />
      <div className="min-h-screen bg-brand-50 flex flex-col items-center pt-32 pb-24 p-6">
        
        <Hero />

        {/* Features Section */}
        <motion.div 
          id="features"
          className="mt-32 max-w-6xl w-full grid grid-cols-1 md:grid-cols-3 gap-8"
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-100px" }}
          transition={{ duration: 0.8, delay: 0.2 }}
        >
          <FeatureCard 
            icon={<ServerCrash className="text-brand-600" size={24} />}
            title="Instant Root Cause"
            description="Our specialized AI agents analyze stack traces against your historical data to find exactly what broke, instantly."
          />
          <FeatureCard 
            icon={<ShieldAlert className="text-brand-600" size={24} />}
            title="Live Streaming UI"
            description="Watch the AI agents work in real-time. Our Server-Sent Events architecture streams the pipeline directly to your browser."
          />
          <FeatureCard 
            icon={<Zap className="text-brand-600" size={24} />}
            title="Actionable Recovery"
            description="Don't just get an alert. Get a step-by-step rollback plan and automated fix recommendations generated on the fly."
          />
          {/* New Features based on your project */}
          <FeatureCard 
            icon={<Network className="text-brand-600" size={24} />}
            title="7-Agent Orchestration"
            description="Powered by LangGraph. A sequential 7-agent pipeline coordinates triage, root cause, and recovery phases deterministically."
          />
          <FeatureCard 
            icon={<BrainCircuit className="text-brand-600" size={24} />}
            title="RAG Memory"
            description="IncidentAI learns from your past. It actively retrieves historical resolutions using vector embeddings to solve new problems faster."
          />
          <FeatureCard 
            icon={<Lock className="text-brand-600" size={24} />}
            title="Enterprise Security"
            description="Built with strict Multi-Tenancy from day one. Your logs, API keys, and incident reports are completely siloed and secure."
          />
        </motion.div>

        <DemoSection />
        
        <PricingSection />

      </div>
    </>
  );
}
