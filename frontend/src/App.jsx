import React from 'react';
import { BrowserRouter, Routes, Route, Navigate, Outlet } from 'react-router-dom';
import LandingPage from './components/landingPage/LandingPage';
import AuthPage from './components/auth/AuthPage';
import Layout from './components/dashboard/Layout';
import Dashboard from './components/dashboard/Dashboard';
import IncidentDetail from './components/dashboard/IncidentDetail';
import Analytics from './components/dashboard/Analytics';
import Settings from './components/dashboard/Settings';

// 1. Import our new AuthProvider and hook
import { AuthProvider, useAuth } from './contexts/AuthContext';

// 2. Rewrite the bouncer to use Firebase state!
const ProtectedRoute = () => {
  const { currentUser } = useAuth();
  
  // If Firebase says we have no user, bounce them!
  if (!currentUser) {
    return <Navigate to="/auth" replace />;
  }
  return <Outlet />;
};

export default function App() {
  return (
    // 3. Wrap everything in the AuthProvider
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/auth" element={<AuthPage />} />

          <Route element={<ProtectedRoute />}>
            <Route path="/dashboard" element={<Layout />}>
              <Route index element={<Dashboard />} />
              <Route path="incidents/:id" element={<IncidentDetail />}/>
              <Route path="analytics" element={<Analytics />}/>
              <Route path="settings" element={<Settings />}/>
            </Route>
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
