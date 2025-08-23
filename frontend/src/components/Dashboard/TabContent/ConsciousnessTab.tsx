import React from 'react';
import { motion } from 'framer-motion';
import { BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Brain, Heart, Sparkles, Eye } from 'lucide-react';
import { AnimatedCard } from '../../shared/AnimatedCard';

interface ConsciousnessTabProps {
  // Props can be added here when needed
}

export const ConsciousnessTab: React.FC<ConsciousnessTabProps> = () => {
  // Component data
  const components = [
    { name: 'Logic', value: 85, color: '#06b6d4' },
    { name: 'Emotion', value: 72, color: '#8b5cf6' },
    { name: 'Memory', value: 90, color: '#f59e0b' },
    { name: 'Creativity', value: 68, color: '#10b981' },
    { name: 'Intuition', value: 78, color: '#ef4444' },
  ];

  // Emotional state metrics
  const emotions = [
    { emotion: 'Confidence', level: 87, icon: '💪', color: 'cyan' },
    { emotion: 'Curiosity', level: 92, icon: '🔍', color: 'purple' },
    { emotion: 'Caution', level: 65, icon: '⚠️', color: 'yellow' },
    { emotion: 'Optimism', level: 78, icon: '✨', color: 'green' },
  ];

  // Personality profile data
  const personalityData = [
    { trait: 'Analytical', value: 35, color: '#06b6d4' },
    { trait: 'Creative', value: 25, color: '#8b5cf6' },
    { trait: 'Aggressive', value: 15, color: '#ef4444' },
    { trait: 'Conservative', value: 25, color: '#10b981' },
  ];

  const RADIAN = Math.PI / 180;
  const renderCustomizedLabel = ({
    cx, cy, midAngle, innerRadius, outerRadius, percent
  }: any) => {
    const radius = innerRadius + (outerRadius - innerRadius) * 0.5;
    const x = cx + radius * Math.cos(-midAngle * RADIAN);
    const y = cy + radius * Math.sin(-midAngle * RADIAN);

    return (
      <text 
        x={x} 
        y={y} 
        fill="white" 
        textAnchor={x > cx ? 'start' : 'end'} 
        dominantBaseline="central"
        className="text-sm font-medium"
      >
        {`${(percent * 100).toFixed(0)}%`}
      </text>
    );
  };

  return (
    <div className="space-y-6">
      {/* Component Bar Chart */}
      <AnimatedCard className="p-6" delay={0}>
        <h3 className="text-xl font-semibold text-white mb-6 flex items-center">
          <Brain className="w-5 h-5 mr-2 text-cyan-400" />
          Consciousness Components
        </h3>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={components}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="name" stroke="#9CA3AF" />
              <YAxis stroke="#9CA3AF" domain={[0, 100]} />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'rgba(0, 0, 0, 0.8)', 
                  border: '1px solid rgba(255, 255, 255, 0.1)',
                  borderRadius: '8px'
                }}
              />
              <Bar dataKey="value" radius={[8, 8, 0, 0]}>
                {components.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </AnimatedCard>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Emotional State Metrics */}
        <AnimatedCard className="p-6" delay={0.1}>
          <h3 className="text-xl font-semibold text-white mb-6 flex items-center">
            <Heart className="w-5 h-5 mr-2 text-red-400" />
            Current Emotional State
          </h3>
          <div className="space-y-4">
            {emotions.map((emotion, index) => (
              <motion.div
                key={emotion.emotion}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2 + index * 0.1 }}
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    <span className="text-2xl">{emotion.icon}</span>
                    <span className="text-white/80 font-medium">{emotion.emotion}</span>
                  </div>
                  <span className={`text-${emotion.color}-400 font-bold`}>{emotion.level}%</span>
                </div>
                <div className="w-full h-3 bg-gray-700 rounded-full overflow-hidden">
                  <motion.div
                    className={`h-full bg-gradient-to-r ${
                      emotion.color === 'cyan' ? 'from-cyan-400 to-cyan-600' :
                      emotion.color === 'purple' ? 'from-purple-400 to-purple-600' :
                      emotion.color === 'yellow' ? 'from-yellow-400 to-yellow-600' :
                      'from-green-400 to-green-600'
                    }`}
                    initial={{ width: 0 }}
                    animate={{ width: `${emotion.level}%` }}
                    transition={{ duration: 1, delay: 0.3 + index * 0.1 }}
                  />
                </div>
              </motion.div>
            ))}
          </div>
          
          {/* Emotional Balance Indicator */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 }}
            className="mt-6 p-4 bg-white/5 rounded-lg border border-white/10"
          >
            <div className="flex items-center justify-between">
              <span className="text-white/70 text-sm">Emotional Balance</span>
              <div className="flex items-center space-x-2">
                <Sparkles className="w-4 h-4 text-yellow-400" />
                <span className="text-yellow-400 font-medium">Stable</span>
              </div>
            </div>
          </motion.div>
        </AnimatedCard>

        {/* Personality Profile Pie Chart */}
        <AnimatedCard className="p-6" delay={0.2}>
          <h3 className="text-xl font-semibold text-white mb-6 flex items-center">
            <Eye className="w-5 h-5 mr-2 text-purple-400" />
            Personality Profile
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={personalityData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={renderCustomizedLabel}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {personalityData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: 'rgba(0, 0, 0, 0.8)', 
                    border: '1px solid rgba(255, 255, 255, 0.1)',
                    borderRadius: '8px'
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          
          {/* Legend */}
          <div className="grid grid-cols-2 gap-3 mt-4">
            {personalityData.map((trait, index) => (
              <motion.div
                key={trait.trait}
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.4 + index * 0.1 }}
                className="flex items-center space-x-2"
              >
                <div 
                  className="w-3 h-3 rounded-full"
                  style={{ backgroundColor: trait.color }}
                />
                <span className="text-white/70 text-sm">{trait.trait}</span>
              </motion.div>
            ))}
          </div>
        </AnimatedCard>
      </div>

      {/* Consciousness Insights */}
      <AnimatedCard className="p-6" delay={0.3}>
        <h3 className="text-xl font-semibold text-white mb-4">Consciousness Insights</h3>
        <div className="grid md:grid-cols-3 gap-4">
          <motion.div
            whileHover={{ scale: 1.02 }}
            className="p-4 bg-cyan-400/10 border border-cyan-400/30 rounded-lg"
          >
            <h4 className="text-cyan-400 font-medium mb-2">Pattern Recognition</h4>
            <p className="text-white/70 text-sm">Neural pathways show 94% accuracy in identifying market patterns</p>
          </motion.div>
          <motion.div
            whileHover={{ scale: 1.02 }}
            className="p-4 bg-purple-400/10 border border-purple-400/30 rounded-lg"
          >
            <h4 className="text-purple-400 font-medium mb-2">Emotional Intelligence</h4>
            <p className="text-white/70 text-sm">Balanced emotional state enhances decision-making by 32%</p>
          </motion.div>
          <motion.div
            whileHover={{ scale: 1.02 }}
            className="p-4 bg-green-400/10 border border-green-400/30 rounded-lg"
          >
            <h4 className="text-green-400 font-medium mb-2">Memory Integration</h4>
            <p className="text-white/70 text-sm">Long-term memory recall improved by 45% in last cycle</p>
          </motion.div>
        </div>
      </AnimatedCard>
    </div>
  );
};
