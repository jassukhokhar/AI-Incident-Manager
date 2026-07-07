import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Link, useNavigate,useSearchParams} from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';

// 1. Import Firebase functions and our specific auth instance
import { signInWithEmailAndPassword, createUserWithEmailAndPassword } from 'firebase/auth';
import { auth } from '../../firebase';

export default function AuthPage() {
  
  const [searchParams] = useSearchParams();
  
  const initialMode = searchParams.get('mode');
  const [isLogin, setIsLogin] = useState(initialMode === 'login');
  
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const navigate = useNavigate();
  
  const handleAuth = async (e) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      if (isLogin) {
        // --- FIREBASE LOG IN FLOW ---
        await signInWithEmailAndPassword(auth, email, password);
        navigate('/dashboard');       
      } else {
        // --- FIREBASE SIGN UP FLOW ---
        await createUserWithEmailAndPassword(auth, email, password);
        navigate('/dashboard');
      }
    } catch (err) {
      // Firebase throws helpful error codes (e.g. auth/user-not-found, auth/weak-password)
      console.error(err);
      setError(err.message.replace('Firebase: ', ''));
    } finally {
      setIsLoading(false);
    }
  };


  return (
    <div className="min-h-screen bg-brand-50 flex items-center justify-center p-6">
      <div className="w-full max-w-md">
        
        {/* Back Link */}
        <Link 
          to="/" 
          className="inline-flex items-center gap-2 text-brand-600 hover:text-brand-900 mb-6 transition-colors font-medium"
        >
          <ArrowLeft size={18} /> Back to home
        </Link>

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

          <form className="space-y-5" onSubmit={handleAuth}>
            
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
                    className="w-full px-4 py-2 border border-brand-100 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500 bg-brand-50 text-brand-900"
                    placeholder="Acme Corp"
                  />
                </motion.div>
              )}
            </AnimatePresence>
            <div className="space-y-1">
              <label className="text-sm font-medium text-brand-900">Email</label>
              <input 
                type="email" 
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="w-full px-4 py-2 border border-brand-100 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500 bg-brand-50 text-brand-900"
                placeholder="you@company.com"
              />
            </div>
            <div className="space-y-1">
              <label className="text-sm font-medium text-brand-900">Password</label>
              <input 
                type="password" 
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full px-4 py-2 border border-brand-100 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500 bg-brand-50 text-brand-900"
                placeholder="••••••••"
              />
            </div>
            {error && <p className="text-sm text-red-500 text-center">{error}</p>}
            <button 
              disabled={isLoading}
              className="w-full bg-brand-900 hover:bg-brand-600 text-white py-3 rounded-lg font-medium transition-colors mt-4 disabled:opacity-50"
            >
              {isLoading ? 'Processing...' : (isLogin ? 'Sign In' : 'Sign Up')}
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
