import React from 'react';
import { motion } from 'framer-motion';

interface AnimatedCardProps {
  children: React.ReactNode;
  className?: string;
  delay?: number;
  hover?: boolean;
}

export const AnimatedCard: React.FC<AnimatedCardProps> = ({ 
  children, 
  className = '', 
  delay = 0,
  hover = true 
}) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay }}
      whileHover={hover ? { 
        scale: 1.02,
        boxShadow: '0 0 30px rgba(6, 182, 212, 0.3)',
      } : {}}
      className={`bg-black/40 backdrop-blur-lg border border-white/10 rounded-2xl p-6 transition-all ${className}`}
    >
      {children}
    </motion.div>
  );
};

interface MetricCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon?: React.ReactNode;
  color?: 'cyan' | 'purple' | 'green' | 'yellow' | 'red' | 'blue';
  trend?: number;
  delay?: number;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  subtitle,
  icon,
  color = 'cyan',
  trend,
  delay = 0
}) => {
  const colorClasses = {
    cyan: 'text-cyan-400 border-cyan-400/20',
    purple: 'text-purple-400 border-purple-400/20',
    green: 'text-green-400 border-green-400/20',
    yellow: 'text-yellow-400 border-yellow-400/20',
    red: 'text-red-400 border-red-400/20',
    blue: 'text-blue-400 border-blue-400/20'
  };

  const glowClasses = {
    cyan: 'shadow-cyan-400/20',
    purple: 'shadow-purple-400/20',
    green: 'shadow-green-400/20',
    yellow: 'shadow-yellow-400/20',
    red: 'shadow-red-400/20',
    blue: 'shadow-blue-400/20'
  };

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.5, delay }}
      whileHover={{ 
        scale: 1.05,
        boxShadow: `0 0 40px rgba(0, 0, 0, 0.3)`,
      }}
      className={`relative bg-black/60 backdrop-blur-xl border ${colorClasses[color]} rounded-2xl p-6 overflow-hidden group`}
    >
      {/* Glow effect */}
      <div className={`absolute inset-0 bg-gradient-to-br from-${color}-500/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300`} />
      
      {/* Content */}
      <div className="relative z-10">
        <div className="flex items-center justify-between mb-2">
          <h3 className="text-white/70 text-sm font-medium">{title}</h3>
          {icon && <div className={colorClasses[color]}>{icon}</div>}
        </div>
        
        <div className="flex items-baseline gap-2">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.5, delay: delay + 0.2 }}
            className={`text-3xl font-bold ${colorClasses[color]}`}
          >
            {value}
          </motion.div>
          
          {trend !== undefined && (
            <motion.div
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.5, delay: delay + 0.3 }}
              className={`text-sm font-medium ${trend >= 0 ? 'text-green-400' : 'text-red-400'}`}
            >
              {trend >= 0 ? '↑' : '↓'} {Math.abs(trend)}%
            </motion.div>
          )}
        </div>
        
        {subtitle && (
          <motion.p
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.5, delay: delay + 0.4 }}
            className="text-white/50 text-xs mt-2"
          >
            {subtitle}
          </motion.p>
        )}
      </div>
      
      {/* Animated border */}
      <motion.div
        className={`absolute inset-0 rounded-2xl ${colorClasses[color]}`}
        style={{
          background: `linear-gradient(90deg, transparent, ${color === 'cyan' ? '#06b6d4' : color === 'purple' ? '#8b5cf6' : color === 'green' ? '#10b981' : color === 'yellow' ? '#f59e0b' : color === 'red' ? '#ef4444' : '#3b82f6'}20, transparent)`,
        }}
        animate={{
          x: [-200, 200],
        }}
        transition={{
          duration: 3,
          repeat: Infinity,
          ease: "linear"
        }}
      />
    </motion.div>
  );
};
