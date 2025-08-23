import React from 'react';
import { motion } from 'framer-motion';
import { Network, Brain, RefreshCw, Settings, Zap } from 'lucide-react';

interface SidebarProps {
  selectedNetwork: string;
  setSelectedNetwork: (network: string) => void;
  consciousnessMode: string;
  setConsciousnessMode: (mode: string) => void;
  tradingPair: string;
  setTradingPair: (pair: string) => void;
  autoRefresh: boolean;
  setAutoRefresh: (refresh: boolean) => void;
  onManualRefresh: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  selectedNetwork,
  setSelectedNetwork,
  consciousnessMode,
  setConsciousnessMode,
  tradingPair,
  setTradingPair,
  autoRefresh,
  setAutoRefresh,
  onManualRefresh
}) => {
  const networks = ['Andromeda Testnet', 'Cosmos Hub', 'Osmosis', 'Juno'];
  const consciousnessModes = [
    { value: 'analytical', label: 'Analytical', icon: '🧮' },
    { value: 'creative', label: 'Creative', icon: '🎨' },
    { value: 'aggressive', label: 'Aggressive', icon: '⚡' },
    { value: 'conservative', label: 'Conservative', icon: '🛡️' },
    { value: 'hive-mind', label: 'Hive Mind', icon: '🧠' }
  ];
  const tradingPairs = ['ANDR/USDC', 'NCT/ANDR', 'ATOM/USDC', 'OSMO/USDC'];

  return (
    <motion.div
      initial={{ x: -300, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      transition={{ duration: 0.5 }}
      className="w-80 bg-black/60 backdrop-blur-xl border-r border-white/10 p-6 space-y-6 overflow-y-auto"
    >
      {/* Header */}
      <div className="space-y-2">
        <div className="flex items-center space-x-2">
          <Brain className="w-6 h-6 text-cyan-400" />
          <h2 className="text-xl font-bold text-white">Control Panel</h2>
        </div>
        <p className="text-white/50 text-sm">Configure consciousness parameters</p>
      </div>

      {/* Network Selector */}
      <div className="space-y-3">
        <label className="flex items-center space-x-2 text-white/70 text-sm font-medium">
          <Network className="w-4 h-4" />
          <span>Network</span>
        </label>
        <div className="space-y-2">
          {networks.map((network) => (
            <motion.button
              key={network}
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => setSelectedNetwork(network)}
              className={`w-full px-4 py-3 rounded-lg border transition-all text-left ${
                selectedNetwork === network
                  ? 'bg-cyan-400/20 border-cyan-400/50 text-cyan-400'
                  : 'bg-white/5 border-white/10 text-white/70 hover:bg-white/10'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">{network}</span>
                {selectedNetwork === network && (
                  <motion.div
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    className="w-2 h-2 bg-cyan-400 rounded-full"
                  />
                )}
              </div>
            </motion.button>
          ))}
        </div>
      </div>

      {/* Consciousness Mode */}
      <div className="space-y-3">
        <label className="flex items-center space-x-2 text-white/70 text-sm font-medium">
          <Brain className="w-4 h-4" />
          <span>Consciousness Mode</span>
        </label>
        <div className="space-y-2">
          {consciousnessModes.map((mode) => (
            <motion.button
              key={mode.value}
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => setConsciousnessMode(mode.value)}
              className={`w-full px-4 py-3 rounded-lg border transition-all text-left ${
                consciousnessMode === mode.value
                  ? 'bg-purple-400/20 border-purple-400/50 text-purple-400'
                  : 'bg-white/5 border-white/10 text-white/70 hover:bg-white/10'
              }`}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <span className="text-lg">{mode.icon}</span>
                  <span className="text-sm font-medium">{mode.label}</span>
                </div>
                {consciousnessMode === mode.value && (
                  <motion.div
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    className="w-2 h-2 bg-purple-400 rounded-full"
                  />
                )}
              </div>
            </motion.button>
          ))}
        </div>
      </div>

      {/* Trading Pair */}
      <div className="space-y-3">
        <label className="flex items-center space-x-2 text-white/70 text-sm font-medium">
          <Zap className="w-4 h-4" />
          <span>Trading Pair</span>
        </label>
        <select
          value={tradingPair}
          onChange={(e) => setTradingPair(e.target.value)}
          className="w-full px-4 py-3 rounded-lg bg-white/5 border border-white/10 text-white focus:border-cyan-400/50 focus:outline-none transition-colors"
        >
          {tradingPairs.map((pair) => (
            <option key={pair} value={pair} className="bg-gray-900">
              {pair}
            </option>
          ))}
        </select>
      </div>

      {/* Real-time Updates */}
      <div className="space-y-3">
        <label className="flex items-center space-x-2 text-white/70 text-sm font-medium">
          <Settings className="w-4 h-4" />
          <span>Updates</span>
        </label>
        <div className="space-y-3">
          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => setAutoRefresh(!autoRefresh)}
            className={`w-full px-4 py-3 rounded-lg border transition-all ${
              autoRefresh
                ? 'bg-green-400/20 border-green-400/50'
                : 'bg-white/5 border-white/10'
            }`}
          >
            <div className="flex items-center justify-between">
              <span className={`text-sm font-medium ${autoRefresh ? 'text-green-400' : 'text-white/70'}`}>
                Real-time Updates
              </span>
              <div className={`w-12 h-6 rounded-full transition-colors ${
                autoRefresh ? 'bg-green-400/50' : 'bg-white/20'
              }`}>
                <motion.div
                  animate={{ x: autoRefresh ? 24 : 0 }}
                  transition={{ type: "spring", stiffness: 500, damping: 30 }}
                  className="w-6 h-6 bg-white rounded-full shadow-lg"
                />
              </div>
            </div>
          </motion.button>

          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={onManualRefresh}
            className="w-full px-4 py-3 rounded-lg bg-white/5 border border-white/10 text-white/70 hover:bg-white/10 transition-all"
          >
            <div className="flex items-center justify-center space-x-2">
              <RefreshCw className="w-4 h-4" />
              <span className="text-sm font-medium">Manual Refresh</span>
            </div>
          </motion.button>
        </div>
      </div>

      {/* Status Indicator */}
      <div className="pt-6 border-t border-white/10">
        <div className="flex items-center space-x-2">
          <motion.div
            animate={{
              scale: [1, 1.2, 1],
              opacity: [1, 0.5, 1],
            }}
            transition={{
              duration: 2,
              repeat: Infinity,
              ease: "easeInOut"
            }}
            className="w-3 h-3 bg-green-400 rounded-full"
          />
          <span className="text-green-400 text-sm font-medium">System Online</span>
        </div>
      </div>
    </motion.div>
  );
};
