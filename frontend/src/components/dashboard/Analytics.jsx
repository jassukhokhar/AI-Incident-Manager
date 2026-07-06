import React from 'react';
import { motion } from 'framer-motion';
import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, 
  BarChart, Bar, PieChart, Pie, Cell 
} from 'recharts';

export default function Analytics() {
  // Mock Data: Incident Trends over the last week
  const trendData = [
    { name: 'Mon', incidents: 4 },
    { name: 'Tue', incidents: 3 },
    { name: 'Wed', incidents: 7 },
    { name: 'Thu', incidents: 2 },
    { name: 'Fri', incidents: 5 },
    { name: 'Sat', incidents: 1 },
    { name: 'Sun', incidents: 0 },
  ];

  // Mock Data: Severity Distribution
  const severityData = [
    { name: 'Critical', value: 2, color: '#ef4444' }, // red-500
    { name: 'High', value: 8, color: '#f97316' },     // orange-500
    { name: 'Medium', value: 15, color: '#eab308' },  // yellow-500
    { name: 'Low', value: 4, color: '#3b82f6' },      // blue-500
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
    >
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-brand-900">System Analytics</h1>
        <p className="text-brand-600">Track incident frequency and AI performance metrics.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Main Line Chart (Spans 2 columns on large screens) */}
        <div className="bg-white border border-brand-100 rounded-2xl shadow-sm p-6 lg:col-span-2">
          <h2 className="text-lg font-bold text-brand-900 mb-6">Incident Trends (7 Days)</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trendData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis 
                  dataKey="name" 
                  axisLine={false} 
                  tickLine={false} 
                  tick={{ fill: '#64748b', fontSize: 12 }} 
                  dy={10}
                />
                <YAxis 
                  axisLine={false} 
                  tickLine={false} 
                  tick={{ fill: '#64748b', fontSize: 12 }} 
                />
                <Tooltip 
                  contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                />
                <Line 
                  type="monotone" 
                  dataKey="incidents" 
                  stroke="#0f172a" 
                  strokeWidth={3}
                  dot={{ r: 4, fill: '#0f172a', strokeWidth: 2, stroke: '#fff' }}
                  activeDot={{ r: 6 }} 
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Donut Chart (Spans 1 column) */}
        <div className="bg-white border border-brand-100 rounded-2xl shadow-sm p-6">
          <h2 className="text-lg font-bold text-brand-900 mb-6">Severity Distribution</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={severityData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {severityData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          
          {/* Custom Legend */}
          <div className="flex flex-wrap gap-4 justify-center mt-4">
            {severityData.map(item => (
              <div key={item.name} className="flex items-center gap-2 text-sm text-brand-600">
                <span className="w-3 h-3 rounded-full" style={{ backgroundColor: item.color }}></span>
                {item.name}
              </div>
            ))}
          </div>
        </div>

      </div>
    </motion.div>
  );
}
