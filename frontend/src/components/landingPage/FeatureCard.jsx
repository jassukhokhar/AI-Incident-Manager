import React from 'react';

export default function FeatureCard({ icon, title, description }) {
  return (
    <div className="bg-white p-8 rounded-2xl shadow-sm border border-brand-100 hover:shadow-md transition-shadow">
      <div className="w-12 h-12 bg-brand-50 rounded-lg flex items-center justify-center mb-6">
        {icon}
      </div>
      <h3 className="text-xl font-bold text-brand-900 mb-3">{title}</h3>
      <p className="text-brand-600 leading-relaxed">
        {description}
      </p>
    </div>
  );
}
