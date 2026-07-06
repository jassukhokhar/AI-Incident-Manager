import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import LandingPage from './components/landingPage/LandingPage';
import AuthPage from './components/auth/AuthPage';
import Layout from './components/dashboard/Layout';
import Dashboard from './components/dashboard/Dashboard';
import IncidentDetail from './components/dashboard/IncidentDetail';
import Analytics from './components/dashboard/Analytics';
import Settings from './components/dashboard/Settings';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Public Routes */}
        <Route path="/" element={<LandingPage />} />
        <Route path="/auth" element={<AuthPage />} />

        {/* Private Dashboard Routes (Nested inside Layout!) */}
        <Route path="/dashboard" element={<Layout />}>
          
          {/* 
            'index' means this renders exactly at /dashboard.
            Because it is inside <Layout>, it renders inside the <Outlet />!
          */}
          <Route index element={<Dashboard />} />

          <Route path="incidents/:id" element={<IncidentDetail />}/>

          <Route path="analytics" element={<Analytics />}/>

          <Route path="settings" element={<Settings />}/>

          
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
