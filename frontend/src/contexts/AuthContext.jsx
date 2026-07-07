// frontend/src/contexts/AuthContext.jsx
import React, { createContext, useContext, useEffect, useState } from 'react';
import { onAuthStateChanged } from 'firebase/auth';
import { auth } from '../firebase';

// 1. Create the context
const AuthContext = createContext();

// 2. Export a custom hook so components can easily grab the user
export function useAuth() {
  return useContext(AuthContext);
}

// 3. Create the Provider component
export function AuthProvider({ children }) {
  const [currentUser, setCurrentUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Firebase observer: triggers immediately on load, and whenever login/logout happens
    const unsubscribe = onAuthStateChanged(auth, (user) => {
      setCurrentUser(user);
      setLoading(false); // We got the initial response from Firebase
    });

    // Cleanup the listener when the app unmounts
    return unsubscribe;
  }, []);

  const value = {
    currentUser
  };

  // Do not render the children (the rest of the app) until Firebase has initialized!
  return (
    <AuthContext.Provider value={value}>
      {!loading && children}
    </AuthContext.Provider>
  );
}
