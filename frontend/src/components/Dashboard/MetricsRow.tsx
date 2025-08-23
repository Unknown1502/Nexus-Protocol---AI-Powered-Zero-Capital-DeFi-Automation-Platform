import React from 'react';
import { motion } from 'framer-motion';
import { Brain, TrendingUp, Network, Coins } from 'lucide-react';
import { MetricCard } from '../shared/AnimatedCard';

interface MetricsRowProps {
  consciousnessLevel: number;
  tradingAccuracy: number;
  hiveMindNodes: number;
  nctPrice: number;
  priceChange24h: number;
}

export const MetricsRow: React.FC<MetricsRowProps> = ({
  consciousnessLevel,
  tradingAccuracy,
  hiveMindNodes,
  nctPrice,
  priceChange24h
}) => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      {/* Consciousness Level */}
      <div className="relative">
        <MetricCard
          title="Consciousness Level"
          value={consciousnessLevel.toFixed(2)}
          subtitle="Neural network awareness"
          icon={<Brain className="w-5 h-5" />}
          color="cyan"
          delay={0}
        />
        <motion.div
          className="absolute bottom-0 left-0 right-0 h-1 bg-gray-700 rounded-b-2xl overflow-hidden"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
        >
          <motion.div
            className="h-full bg-gradient-to-r from-cyan-400 to-cyan-600"
            initial={{ width: 0 }}
            animate={{ width: `${consciousnessLevel * 100}%` }}
            transition={{ duration: 1, delay: 0.7 }}
          />
        </motion.div>
      </div>

      {/* Trading Accuracy */}
      <div className="relative">
        <MetricCard
          title="Trading Accuracy"
          value={`${tradingAccuracy}%`}
          subtitle="Enhanced with consciousness"
          icon={<TrendingUp className="w-5 h-5" />}
          color="green"
          trend={2.5}
          delay={0.1}
        />
        <motion.div
          className="absolute -top-2 -right-2"
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ delay: 0.8, type: "spring" }}
        >
          <div className="px-2 py-1 bg-green-400/20 border border-green-400/50 rounded-full">
            <span className="text-xs text-green-400 font-medium">AI Enhanced</span>
          </div>
        </motion.div>
      </div>

      {/* Hive Mind Nodes */}
      <div className="relative">
        <MetricCard
          title="Hive Mind Nodes"
          value={hiveMindNodes}
          subtitle="Active cross-chain nodes"
          icon={<Network className="w-5 h-5" />}
          color="purple"
          delay={0.2}
        />
        <motion.div
          className="absolute top-4 right-4"
          animate={{
            scale: [1, 1.2, 1],
            opacity: [0.5, 1, 0.5],
          }}
          transition={{
            duration: 2,
            repeat: Infinity,
            ease: "easeInOut"
          }}
        >
          <div className="w-2 h-2 bg-purple-400 rounded-full" />
        </motion.div>
      </div>

      {/* NCT Token Price */}
      <div className="relative">
        <MetricCard
          title="NCT Token Price"
          value={`$${nctPrice.toFixed(4)}`}
          subtitle="Live price in USD"
          icon={<Coins className="w-5 h-5" />}
          color={priceChange24h >= 0 ? "green" : "red"}
          trend={priceChange24h}
          delay={0.3}
        />
        <motion.div
          className="absolute top-4 left-4"
          animate={{
            rotate: [0, 360],
          }}
          transition={{
            duration: 20,
            repeat: Infinity,
            ease: "linear"
          }}
        >
          <div className="w-8 h-8 rounded-full border-2 border-dashed border-yellow-400/30" />
        </motion.div>
      </div>
    </div>
  );
};
