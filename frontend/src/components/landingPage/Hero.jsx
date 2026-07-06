import React from 'react';
import { motion } from 'framer-motion';
import { Zap } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function Hero() {
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.2, delayChildren: 0.1 } }
  };
  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: { opacity: 1, y: 0, transition: { duration: 0.6, ease: "easeOut" } }
  };

  return (
    <motion.div 
      className="max-w-4xl text-center"
      variants={containerVariants}
      initial="hidden"
      animate="visible"
    >
      <motion.div variants={itemVariants} className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-brand-100 text-brand-600 text-sm font-medium mb-6">
        <Zap size={16} className="text-brand-500" />
        <span>v2.0 is now live</span>
      </motion.div>

      <motion.h1 variants={itemVariants} className="text-5xl md:text-7xl font-extrabold tracking-tight text-brand-900 mb-6">
        Incident Response, <br />
        <span className="text-brand-500">Solved by AI.</span>
      </motion.h1>

      <motion.p variants={itemVariants} className="text-lg text-brand-600 max-w-2xl mx-auto mb-10 leading-relaxed">
        Stop digging through logs at 3 AM. Our Multi-Agent AI instantly diagnoses root causes, assesses severity, and streams live recovery plans directly to your team.
      </motion.p>

      <motion.div variants={itemVariants} className="flex gap-4 justify-center">
        <Link to="/auth" className="bg-brand-900 hover:bg-brand-600 text-white px-8 py-3 rounded-lg font-medium transition-colors shadow-sm">
          Get Started
        </Link>
          <a href="#demo" className="bg-white border border-brand-100 text-brand-900 hover:bg-brand-100 px-8 py-3 rounded-lg font-medium transition-colors shadow-sm inline-flex items-center justify-center">
            View Demo
          </a>
      </motion.div>
    </motion.div>
  );
}
