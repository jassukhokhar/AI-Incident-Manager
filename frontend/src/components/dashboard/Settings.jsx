import React from 'react';
import { motion } from 'framer-motion';
import { Users, Shield, Key, Bell, UserPlus } from 'lucide-react';

export default function Settings() {
  const users = [
    { id: 1, name: 'Alice Engineering', email: 'alice@company.com', role: 'Admin', status: 'Active' },
    { id: 2, name: 'Bob Operations', email: 'bob@company.com', role: 'Analyst', status: 'Active' },
    { id: 3, name: 'Charlie Viewer', email: 'charlie@company.com', role: 'Viewer', status: 'Offline' },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="max-w-5xl mx-auto"
    >
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-brand-900">Settings & Administration</h1>
        <p className="text-brand-600">Manage your organization, users, and API keys.</p>
      </div>

      <div className="flex flex-col lg:flex-row gap-8">
        
        {/* Settings Sidebar Nav */}
        <div className="w-full lg:w-64 shrink-0 space-y-1">
          <button className="w-full flex items-center gap-3 px-4 py-3 bg-white text-brand-900 font-bold rounded-xl shadow-sm border border-brand-100">
            <Users size={18} className="text-brand-500" /> User Management
          </button>
          <button className="w-full flex items-center gap-3 px-4 py-3 text-brand-600 font-medium hover:bg-brand-50 rounded-xl transition-colors">
            <Shield size={18} /> Security & Roles
          </button>
          <button className="w-full flex items-center gap-3 px-4 py-3 text-brand-600 font-medium hover:bg-brand-50 rounded-xl transition-colors">
            <Key size={18} /> API Keys
          </button>
          <button className="w-full flex items-center gap-3 px-4 py-3 text-brand-600 font-medium hover:bg-brand-50 rounded-xl transition-colors">
            <Bell size={18} /> Notifications
          </button>
        </div>

        {/* Settings Content Area */}
        <div className="flex-1 bg-white border border-brand-100 rounded-2xl shadow-sm p-8">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-xl font-bold text-brand-900">Organization Users</h2>
            <button className="bg-brand-900 hover:bg-brand-600 text-white px-4 py-2 rounded-lg font-medium transition-colors flex items-center gap-2 text-sm shadow-sm">
              <UserPlus size={16} /> Invite User
            </button>
          </div>

          <div className="overflow-hidden border border-brand-100 rounded-xl">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-brand-50 border-b border-brand-100 text-brand-600 text-sm">
                  <th className="px-6 py-4 font-medium">User</th>
                  <th className="px-6 py-4 font-medium">Role</th>
                  <th className="px-6 py-4 font-medium">Status</th>
                  <th className="px-6 py-4 font-medium text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-brand-100">
                {users.map((user) => (
                  <tr key={user.id} className="hover:bg-brand-50/30 transition-colors">
                    <td className="px-6 py-4">
                      <div className="font-bold text-brand-900">{user.name}</div>
                      <div className="text-sm text-brand-500">{user.email}</div>
                    </td>
                    <td className="px-6 py-4">
                      <span className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wide bg-brand-100 text-brand-700">
                        {user.role}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center gap-2">
                        <span className={`h-2.5 w-2.5 rounded-full ${user.status === 'Active' ? 'bg-green-500' : 'bg-brand-300'}`}></span>
                        <span className="text-sm font-medium text-brand-600">{user.status}</span>
                      </div>
                    </td>
                    <td className="px-6 py-4 text-right">
                      <button className="text-brand-500 font-medium hover:text-brand-900 transition-colors text-sm">Edit</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

      </div>
    </motion.div>
  );
}
