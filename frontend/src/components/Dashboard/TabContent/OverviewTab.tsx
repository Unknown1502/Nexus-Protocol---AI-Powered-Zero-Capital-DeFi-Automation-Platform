import React from 'react';
import { motion } from 'framer-motion';
import { LineChart, Line, RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { Activity, Shield, Database, Shuffle } from 'lucide-react';
import { AnimatedCard } from '../../shared/AnimatedCard';

interface OverviewTabProps {
  performanceData?: any;
}

export const OverviewTab: React.FC<OverviewTabProps> = ({
  performanceData
}) => {
  // Sample data for consciousness evolution
  const evolutionData = Array.from({ length: 30 }, (_, i) => ({
    day: i + 1,
    consciousness: 0.5 + Math.sin(i / 5) * 0.3 + Math.random() * 0.1,
    awareness: 0.6 + Math.cos(i / 4) * 0.2 + Math.random() * 0.1,
    intuition: 0.7 + Math.sin(i / 3) * 0.2 + Math.random() * 0.05
  }));

  // Performance radar data
  const radarData = [
    { metric: 'Accuracy', value: performanceData?.accuracy || 85, fullMark: 100 },
    { metric: 'Profit', value: performanceData?.profit || 72, fullMark: 100 },
    { metric: 'Risk Mgmt', value: performanceData?.risk || 90, fullMark: 100 },
    { metric: 'Efficiency', value: performanceData?.efficiency || 78, fullMark: 100 },
    { metric: 'Learning', value: performanceData?.learning || 88, fullMark: 100 },
  ];

  const adoComponents = [
    { name: 'CW20 Token', status: 'active', icon: <Database className="w-5 h-5" />, health: 98 },
    { name: 'Marketplace', status: 'active', icon: <Activity className="w-5 h-5" />, health: 95 },
    { name: 'Vault', status: 'syncing', icon: <Shield className="w-5 h-5" />, health: 87 },
    { name: 'Splitter', status: 'active', icon: <Shuffle className="w-5 h-5" />, health: 92 },
  ];

  return (
    <div className="space-y-6">
      {/* Consciousness Evolution Chart */}
      <AnimatedCard className="p-6" delay={0}>
        <h3 className="text-xl font-semibold text-white mb-6 flex items-center">
          <Activity className="w-5 h-5 mr-2 text-cyan-400" />
          Consciousness Evolution (30-Day Trend)
        </h3>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={evolutionData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis 
                dataKey="day" 
                stroke="#9CA3AF"
                label={{ value: 'Days', position: 'insideBottom', offset: -5 }}
              />
              <YAxis 
                stroke="#9CA3AF"
                domain={[0, 1]}
                label={{ value: 'Level', angle: -90, position: 'insideLeft' }}
              />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'rgba(0, 0, 0, 0.8)', 
                  border: '1px solid rgba(255, 255, 255, 0.1)',
                  borderRadius: '8px'
                }}
              />
              <Legend />
              <Line 
                type="monotone" 
                dataKey="consciousness" 
                stroke="#06b6d4" 
                strokeWidth={2}
                dot={false}
                name="Consciousness"
              />
              <Line 
                type="monotone" 
                dataKey="awareness" 
                stroke="#8b5cf6" 
                strokeWidth={2}
                dot={false}
                name="Awareness"
              />
              <Line 
                type="monotone" 
                dataKey="intuition" 
                stroke="#f59e0b" 
                strokeWidth={2}
                dot={false}
                name="Intuition"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </AnimatedCard>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Performance Radar Chart */}
        <AnimatedCard className="p-6" delay={0.1}>
          <h3 className="text-xl font-semibold text-white mb-6">Performance Metrics</h3>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData}>
                <PolarGrid stroke="#374151" />
                <PolarAngleAxis dataKey="metric" stroke="#9CA3AF" />
                <PolarRadiusAxis angle={90} domain={[0, 100]} stroke="#9CA3AF" />
                <Radar 
                  name="Performance" 
                  dataKey="value" 
                  stroke="#8b5cf6" 
                  fill="#8b5cf6" 
                  fillOpacity={0.3}
                />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: 'rgba(0, 0, 0, 0.8)', 
                    border: '1px solid rgba(255, 255, 255, 0.1)',
                    borderRadius: '8px'
                  }}
                />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </AnimatedCard>

        {/* ADO Status Indicators */}
        <AnimatedCard className="p-6" delay={0.2}>
          <h3 className="text-xl font-semibold text-white mb-6">ADO Components Status</h3>
          <div className="space-y-4">
            {adoComponents.map((ado, index) => (
              <motion.div
                key={ado.name}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.3 + index * 0.1 }}
                className="flex items-center justify-between p-4 bg-white/5 rounded-lg border border-white/10"
              >
                <div className="flex items-center space-x-3">
                  <div className={`p-2 rounded-lg ${
                    ado.status === 'active' ? 'bg-green-400/20 text-green-400' :
                    ado.status === 'syncing' ? 'bg-yellow-400/20 text-yellow-400' :
                    'bg-red-400/20 text-red-400'
                  }`}>
                    {ado.icon}
                  </div>
                  <div>
                    <p className="text-white font-medium">{ado.name}</p>
                    <p className={`text-xs ${
                      ado.status === 'active' ? 'text-green-400' :
                      ado.status === 'syncing' ? 'text-yellow-400' :
                      'text-red-400'
                    }`}>
                      {ado.status.toUpperCase()}
                    </p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-white font-medium">{ado.health}%</p>
                  <div className="w-24 h-2 bg-gray-700 rounded-full mt-1 overflow-hidden">
                    <motion.div
                      className={`h-full ${
                        ado.health > 90 ? 'bg-green-400' :
                        ado.health > 70 ? 'bg-yellow-400' :
                        'bg-red-400'
                      }`}
                      initial={{ width: 0 }}
                      animate={{ width: `${ado.health}%` }}
                      transition={{ duration: 1, delay: 0.5 + index * 0.1 }}
                    />
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </AnimatedCard>
      </div>
    </div>
  );
};
