import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

export default function AuthPage() {
  const [isLogin, setIsLogin] = useState(true);

  return (
    <div className="min-h-screen bg-brand-50 flex items-center justify-center p-6">
      <div className="w-full max-w-md">
        
        {/* The Card */}
        <div className="bg-white p-8 rounded-2xl shadow-sm border border-brand-100">
          <div className="text-center mb-8">
            <h2 className="text-3xl font-bold text-brand-900">
              {isLogin ? 'Welcome back' : 'Create an account'}
            </h2>
            <p className="text-brand-600 mt-2">
              {isLogin ? 'Enter your details to access your dashboard.' : 'Start automating your incident response.'}
            </p>
          </div>

          <form className="space-y-5" onSubmit={(e) => e.preventDefault()}>
            
            <AnimatePresence mode="popLayout">
              {!isLogin && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  exit={{ opacity: 0, height: 0 }}
                  className="space-y-1"
                >
                  <label className="text-sm font-medium text-brand-900">Organization Name</label>
                  <input 
                    type="text" 
                    className="w-full px-4 py-2 border border-brand-100 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500 bg-brand-50"
                    placeholder="Acme Corp"
                  />
                </motion.div>
              )}
            </AnimatePresence>

            <div className="space-y-1">
              <label className="text-sm font-medium text-brand-900">Email</label>
              <input 
                type="email" 
                className="w-full px-4 py-2 border border-brand-100 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500 bg-brand-50"
                placeholder="you@company.com"
              />
            </div>

            <div className="space-y-1">
              <label className="text-sm font-medium text-brand-900">Password</label>
              <input 
                type="password" 
                className="w-full px-4 py-2 border border-brand-100 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500 bg-brand-50"
                placeholder="••••••••"
              />
            </div>

            <button className="w-full bg-brand-900 hover:bg-brand-600 text-white py-3 rounded-lg font-medium transition-colors mt-4">
              {isLogin ? 'Sign In' : 'Sign Up'}
            </button>
          </form>

          {/* Toggle */}
          <div className="mt-6 text-center text-sm text-brand-600">
            {isLogin ? "Don't have an account? " : "Already have an account? "}
            <button 
              onClick={() => setIsLogin(!isLogin)}
              className="text-brand-900 font-bold hover:underline focus:outline-none"
            >
              {isLogin ? 'Sign up' : 'Log in'}
            </button>
          </div>
        </div>

      </div>
    </div>
  );
}
