import React from 'react';
import { motion } from 'framer-motion';
import { Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from 'recharts';
import { TrendingUp, DollarSign, AlertCircle, Target } from 'lucide-react';
import { AnimatedCard } from '../../shared/AnimatedCard';

interface TradingTabProps {
  tradingData?: any;
}

export const TradingTab: React.FC<TradingTabProps> = () => {
  // 7-day P&L data
  const pnlData = Array.from({ length: 7 }, (_, i) => {
    const date = new Date();
    date.setDate(date.getDate() - (6 - i));
    return {
      day: date.toLocaleDateString('en', { weekday: 'short' }),
      pnl: Math.random() * 20000 - 5000,
      cumulative: 0
    };
  });

  // Calculate cumulative P&L
  let cumulative = 0;
  pnlData.forEach(day => {
    cumulative += day.pnl;
    day.cumulative = cumulative;
  });

  // Strategy allocation
  const strategyData = [
    { name: 'Momentum', value: 35, color: '#06b6d4' },
    { name: 'Mean Reversion', value: 25, color: '#8b5cf6' },
    { name: 'Arbitrage', value: 20, color: '#f59e0b' },
    { name: 'Market Making', value: 20, color: '#10b981' },
  ];

  // Active positions
  const positions = [
    { pair: 'ANDR/USDC', side: 'LONG', size: 10000, entry: 0.4532, current: 0.4687, pnl: 342.50, pnlPercent: 3.42 },
    { pair: 'NCT/ANDR', side: 'SHORT', size: 5000, entry: 1.2340, current: 1.2150, pnl: 95.00, pnlPercent: 1.54 },
    { pair: 'ATOM/USDC', side: 'LONG', size: 8000, entry: 9.8765, current: 10.1234, pnl: 197.52, pnlPercent: 2.50 },
    { pair: 'OSMO/USDC', side: 'LONG', size: 12000, entry: 0.8901, current: 0.8756, pnl: -174.00, pnlPercent: -1.63 },
  ];

  // Trading signals
  const signals = [
    { time: '2 min ago', pair: 'ANDR/USDC', action: 'BUY', confidence: 92, reason: 'Bullish divergence detected' },
    { time: '5 min ago', pair: 'NCT/ANDR', action: 'SELL', confidence: 87, reason: 'Resistance level reached' },
    { time: '12 min ago', pair: 'ATOM/USDC', action: 'HOLD', confidence: 78, reason: 'Consolidation phase' },
    { time: '18 min ago', pair: 'OSMO/USDC', action: 'BUY', confidence: 95, reason: 'Support bounce confirmed' },
  ];

  return (
    <div className="space-y-6">
      {/* 7-day P&L Chart */}
      <AnimatedCard className="p-6" delay={0}>
        <h3 className="text-xl font-semibold text-white mb-6 flex items-center">
          <TrendingUp className="w-5 h-5 mr-2 text-cyan-400" />
          7-Day P&L Performance
        </h3>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={pnlData}>
              <defs>
                <linearGradient id="colorPnl" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#06b6d4" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="#06b6d4" stopOpacity={0.1}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="day" stroke="#9CA3AF" />
              <YAxis stroke="#9CA3AF" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'rgba(0, 0, 0, 0.8)', 
                  border: '1px solid rgba(255, 255, 255, 0.1)',
                  borderRadius: '8px'
                }}
                formatter={(value: any) => [`$${value.toFixed(2)}`, 'P&L']}
              />
              <Area
                type="monotone"
                dataKey="cumulative"
                stroke="#06b6d4"
                fillOpacity={1}
                fill="url(#colorPnl)"
                strokeWidth={2}
              />
              <Line
                type="monotone"
                dataKey="pnl"
                stroke="#8b5cf6"
                strokeWidth={2}
                dot={{ fill: '#8b5cf6', r: 4 }}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
        <div className="flex items-center justify-between mt-4 pt-4 border-t border-white/10">
          <div className="text-center">
            <p className="text-white/70 text-sm">Total P&L</p>
            <p className={`text-2xl font-bold ${cumulative >= 0 ? 'text-green-400' : 'text-red-400'}`}>
              ${cumulative.toFixed(2)}
            </p>
          </div>
          <div className="text-center">
            <p className="text-white/70 text-sm">Win Rate</p>
            <p className="text-2xl font-bold text-cyan-400">73%</p>
          </div>
          <div className="text-center">
            <p className="text-white/70 text-sm">Sharpe Ratio</p>
            <p className="text-2xl font-bold text-purple-400">2.34</p>
          </div>
        </div>
      </AnimatedCard>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Strategy Allocation */}
        <AnimatedCard className="p-6" delay={0.1}>
          <h3 className="text-xl font-semibold text-white mb-6 flex items-center">
            <Target className="w-5 h-5 mr-2 text-purple-400" />
            Strategy Allocation
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={strategyData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  fill="#8884d8"
                  paddingAngle={5}
                  dataKey="value"
                >
                  {strategyData.map((entry, index) => (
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
          <div className="grid grid-cols-2 gap-3 mt-4">
            {strategyData.map((strategy, index) => (
              <motion.div
                key={strategy.name}
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.2 + index * 0.1 }}
                className="flex items-center space-x-2"
              >
                <div 
                  className="w-3 h-3 rounded-full"
                  style={{ backgroundColor: strategy.color }}
                />
                <span className="text-white/70 text-sm">{strategy.name}: {strategy.value}%</span>
              </motion.div>
            ))}
          </div>
        </AnimatedCard>

        {/* Live Trading Signals */}
        <AnimatedCard className="p-6" delay={0.2}>
          <h3 className="text-xl font-semibold text-white mb-6 flex items-center">
            <AlertCircle className="w-5 h-5 mr-2 text-yellow-400" />
            Live Trading Signals
          </h3>
          <div className="space-y-3">
            {signals.map((signal, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.3 + index * 0.1 }}
                className={`p-3 rounded-lg border ${
                  signal.action === 'BUY' ? 'bg-green-400/10 border-green-400/30' :
                  signal.action === 'SELL' ? 'bg-red-400/10 border-red-400/30' :
                  'bg-yellow-400/10 border-yellow-400/30'
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="text-white font-medium">{signal.pair}</span>
                  <span className={`text-xs font-bold px-2 py-1 rounded ${
                    signal.action === 'BUY' ? 'bg-green-400/20 text-green-400' :
                    signal.action === 'SELL' ? 'bg-red-400/20 text-red-400' :
                    'bg-yellow-400/20 text-yellow-400'
                  }`}>
                    {signal.action}
                  </span>
                </div>
                <p className="text-white/70 text-sm mb-1">{signal.reason}</p>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-white/50">{signal.time}</span>
                  <span className="text-cyan-400">Confidence: {signal.confidence}%</span>
                </div>
              </motion.div>
            ))}
          </div>
        </AnimatedCard>
      </div>

      {/* Active Positions Table */}
      <AnimatedCard className="p-6" delay={0.3}>
        <h3 className="text-xl font-semibold text-white mb-6 flex items-center">
          <DollarSign className="w-5 h-5 mr-2 text-green-400" />
          Active Positions
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-white/10">
                <th className="text-left py-3 px-4 text-white/70 font-medium">Pair</th>
                <th className="text-left py-3 px-4 text-white/70 font-medium">Side</th>
                <th className="text-left py-3 px-4 text-white/70 font-medium">Size</th>
                <th className="text-left py-3 px-4 text-white/70 font-medium">Entry</th>
                <th className="text-left py-3 px-4 text-white/70 font-medium">Current</th>
                <th className="text-left py-3 px-4 text-white/70 font-medium">P&L</th>
                <th className="text-left py-3 px-4 text-white/70 font-medium">%</th>
              </tr>
            </thead>
            <tbody>
              {positions.map((position, index) => (
                <motion.tr
                  key={index}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.4 + index * 0.1 }}
                  className="border-b border-white/5 hover:bg-white/5 transition-colors"
                >
                  <td className="py-3 px-4 text-white">{position.pair}</td>
                  <td className="py-3 px-4">
                    <span className={`text-sm font-medium ${
                      position.side === 'LONG' ? 'text-green-400' : 'text-red-400'
                    }`}>
                      {position.side}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-white/80">${position.size.toLocaleString()}</td>
                  <td className="py-3 px-4 text-white/80">{position.entry}</td>
                  <td className="py-3 px-4 text-white/80">{position.current}</td>
                  <td className={`py-3 px-4 font-medium ${
                    position.pnl >= 0 ? 'text-green-400' : 'text-red-400'
                  }`}>
                    ${position.pnl.toFixed(2)}
                  </td>
                  <td className={`py-3 px-4 font-medium ${
                    position.pnlPercent >= 0 ? 'text-green-400' : 'text-red-400'
                  }`}>
                    {position.pnlPercent >= 0 ? '+' : ''}{position.pnlPercent.toFixed(2)}%
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>
      </AnimatedCard>
    </div>
  );
};
