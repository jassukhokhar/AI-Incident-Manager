import React from 'react';
import { Outlet, Link, useLocation } from 'react-router-dom';
import { ShieldAlert, LayoutDashboard, Settings, LogOut, Bell, BarChart3 } from 'lucide-react';

import ChatPanel from './ChatPanel';

export default function Layout() {
  // useLocation tells us the current URL so we can highlight the active menu item
  const location = useLocation();

  const navItems = [
    { name: 'Dashboard', path: '/dashboard', icon: <LayoutDashboard size={20} /> },
    { name: 'Analytics', path: '/dashboard/analytics', icon: <BarChart3 size={20} /> },
    { name: 'Settings', path: '/dashboard/settings', icon: <Settings size={20} /> },
  ];

  return (
    <div className="flex h-screen bg-brand-50 font-sans text-brand-900">
      
      {/* 1. THE SIDEBAR (Fixed on the left) */}
      <aside className="w-64 bg-brand-950 text-brand-50 flex flex-col border-r border-brand-900 shadow-xl z-20 relative">
        <div className="h-16 flex items-center px-6 border-b border-brand-900/50">
          <ShieldAlert className="text-brand-500 mr-2" size={24} />
          <span className="font-bold tracking-wide text-lg text-white">IncidentAI</span>
        </div>

        <nav className="flex-1 py-6 px-4 space-y-2">
          {navItems.map((item) => {
            const isActive = location.pathname === item.path;
            return (
              <Link 
                key={item.name} 
                to={item.path}
                className={`flex items-center px-4 py-3 rounded-xl transition-all duration-200 ${
                  isActive 
                    ? 'bg-brand-500/20 text-brand-50 border border-brand-500/30' 
                    : 'text-brand-100/60 hover:bg-brand-900 hover:text-white'
                }`}
              >
                {item.icon}
                <span className="ml-3 font-medium">{item.name}</span>
              </Link>
            )
          })}
        </nav>
      </aside>

      {/* 2. THE MAIN CONTENT WRAPPER */}
      <div className="flex-1 flex flex-col overflow-hidden relative">
        
        {/* Top Navbar */}
        <header className="h-16 bg-white/50 backdrop-blur-md border-b border-brand-100 flex items-center justify-end px-8 shrink-0 z-10 sticky top-0">
          <div className="w-8 h-8 rounded-full bg-brand-900 text-white flex items-center justify-center font-bold text-sm shadow-sm">
            U
          </div>
        </header>

        {/* 3. THE OUTLET (Where the magic happens) */}
        <main className="flex-1 overflow-auto p-8">
          <div className="max-w-6xl mx-auto">
            
            {/* React Router will inject Dashboard.jsx or IncidentDetail.jsx right here! */}
            <Outlet />
            
          </div>
        </main>

        {/* 4. AI CHAT PANEL */}
        <ChatPanel />
        
      </div>

    </div>
  );
}
