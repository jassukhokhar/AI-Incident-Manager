import React from 'react';
import { ShieldAlert } from 'lucide-react';
import { Link } from 'react-router-dom';

import { useAuth } from '../../contexts/AuthContext';

export default function Navbar() {

  const { currentUser } = useAuth()

  return (
    <nav className="fixed top-0 w-full z-50 bg-brand-50/80 backdrop-blur-md border-b border-brand-100">
      <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
        
        {/* Logo */}
        <div className="flex items-center gap-2">
          <ShieldAlert className="text-brand-600" size={24} />
          <span className="font-bold text-xl text-brand-900 tracking-tight">IncidentAI</span>
        </div>

        {/* Navigation Links (Hidden on small screens) */}
        <div className="hidden md:flex items-center gap-8 text-sm font-medium text-brand-600">
          <a href="#features" className="hover:text-brand-900 transition-colors">Features</a>
          <a href="#demo" className="hover:text-brand-900 transition-colors">Product Demo</a>
          <a href="#pricing" className="hover:text-brand-900 transition-colors">Pricing</a>
        </div>

{/* --- REPLACED AUTH BUTTONS --- */}
        <div className="flex items-center gap-4">
          {currentUser ? (
            // If they are already logged in, just show a Dashboard button!
            <Link to="/dashboard" className="bg-brand-900 hover:bg-brand-600 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors">
              Go to Dashboard &rarr;
            </Link>
          ) : (
            // If they are logged out, show the standard Login/Signup buttons
            <>
              <Link to="/auth?mode=login" className="text-sm font-medium text-brand-900 hover:text-brand-600 transition-colors">
                Log in
              </Link>
              <Link to="/auth?mode=signup" className="bg-brand-900 hover:bg-brand-600 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors">
                Get Started
              </Link>   
            </>
          )}
        </div>

      </div>
    </nav>
  );
}
