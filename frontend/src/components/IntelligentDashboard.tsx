import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence, Variants } from 'framer-motion';
import {
  LineChart, Line, AreaChart, Area, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell, RadarChart,
  PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar
} from 'recharts';
import { 
  TrendingUp, TrendingDown, Activity, DollarSign,
  Shield, Zap, CheckCircle, Brain, Settings, Menu, X, 
  ChevronRight, BarChart3, LineChartIcon, Layers,
  Cloud, GitBranch, FileText, RefreshCw
} from 'lucide-react';

// Animation variants
const containerVariants: Variants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
      delayChildren: 0.2
    }
  }
};

const itemVariants: Variants = {
  hidden: { y: 20, opacity: 0 },
  visible: {
    y: 0,
    opacity: 1,
    transition: {
      type: "spring",
      stiffness: 100
    }
  }
};

interface MetricCardProps {
  title: string;
  value: string | number;
  change: number;
  icon: React.ReactNode;
  color: string;
  prefix?: string;
  suffix?: string;
}

const MetricCard: React.FC<MetricCardProps> = ({ 
  title, value, change, icon, color, prefix = '', suffix = '' 
}) => {
  const isPositive = change >= 0;
  
  return (
    <motion.div
      variants={itemVariants}
      whileHover={{ scale: 1.02, boxShadow: "0 10px 30px rgba(0,0,0,0.1)" }}
      className="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-lg border border-gray-100 dark:border-gray-700"
    >
      <div className="flex items-center justify-between mb-4">
        <div className={`p-3 rounded-xl ${color} bg-opacity-10`}>
          {icon}
        </div>
        <motion.div 
          className={`flex items-center gap-1 text-sm font-semibold ${
            isPositive ? 'text-green-500' : 'text-red-500'
          }`}
        >
          {isPositive ? <TrendingUp size={16} /> : <TrendingDown size={16} />}
          {Math.abs(change)}%
        </motion.div>
      </div>
      <h3 className="text-gray-600 dark:text-gray-400 text-sm font-medium mb-1">
        {title}
      </h3>
      <p className="text-2xl font-bold text-gray-900 dark:text-white">
        {prefix}{typeof value === 'number' ? value.toLocaleString() : value}{suffix}
      </p>
    </motion.div>
  );
};

const IntelligentDashboard: React.FC = () => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [selectedTimeframe, setSelectedTimeframe] = useState('24h');
  const [selectedChart, setSelectedChart] = useState('area');
  const [loading, setLoading] = useState(true);
  const [transactionHistory, setTransactionHistory] = useState<any[]>([]);
  const [opportunities, setOpportunities] = useState<any[]>([]);
  
  // Real-time data from API
  const [realtimeData, setRealtimeData] = useState({
    totalVolume: 0,
    totalProfit: 0,
    successRate: 0,
    activePositions: 0,
    gasOptimized: 0,
    mevProtection: 0
  });

  const [chartData, setChartData] = useState<any[]>([]);
  const [pieData, setPieData] = useState<any[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const [apiError, setApiError] = useState<string | null>(null);

  // API Base URL - using real data API
  const API_URL = 'http://localhost:8001';

  // Execute arbitrage opportunity
  const executeArbitrage = async (opportunity: any) => {
    try {
      console.log('Executing arbitrage opportunity:', opportunity);
      
      // Show loading state
      const button = document.querySelector(`[data-opp-id="${opportunity.id}"]`) as HTMLButtonElement;
      if (button) {
        button.disabled = true;
        button.textContent = 'Executing...';
        button.className = button.className.replace('bg-purple-500 hover:bg-purple-600', 'bg-gray-400 cursor-not-allowed');
      }

      // Make API call to execute the trade
      const response = await fetch(`${API_URL}/api/execute`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          opportunity_id: opportunity.id,
          pair: opportunity.pair,
          buy_exchange: opportunity.buy_exchange,
          sell_exchange: opportunity.sell_exchange,
          amount: Math.min(opportunity.volume || 1000, 5000), // Cap at $5000 for demo
          slippage_tolerance: 0.005 // 0.5%
        })
      });

      const result = await response.json();
      
      if (result.success) {
        // Show success feedback
        if (button) {
          button.textContent = 'Success!';
          button.className = button.className.replace('bg-gray-400 cursor-not-allowed', 'bg-green-500');
          setTimeout(() => {
            button.disabled = false;
            button.textContent = 'Execute';
            button.className = button.className.replace('bg-green-500', 'bg-purple-500 hover:bg-purple-600');
          }, 3000);
        }
        
        // Refresh data to show updated metrics
        await fetchMetrics();
        await fetchTransactions();
        
        console.log('Arbitrage executed successfully:', result);
      } else {
        throw new Error(result.message || 'Execution failed');
      }
    } catch (error) {
      console.error('Error executing arbitrage:', error);
      
      // Show error feedback
      const button = document.querySelector(`[data-opp-id="${opportunity.id}"]`) as HTMLButtonElement;
      if (button) {
        button.textContent = 'Failed';
        button.className = button.className.replace('bg-gray-400 cursor-not-allowed', 'bg-red-500');
        setTimeout(() => {
          button.disabled = false;
          button.textContent = 'Execute';
          button.className = button.className.replace('bg-red-500', 'bg-purple-500 hover:bg-purple-600');
        }, 3000);
      }
      
      // Show error message to user
      setApiError(`Execution failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
      setTimeout(() => setApiError(null), 5000);
    }
  };

  // Fetch metrics from real data API
  const fetchMetrics = async () => {
    try {
      const response = await fetch(`${API_URL}/api/metrics`);
      if (!response.ok) throw new Error('Failed to fetch metrics');
      const data = await response.json();
      
      if (data.success) {
        setRealtimeData({
          totalVolume: data.data.total_volume || 0,
          totalProfit: data.data.total_profit || 0,
          successRate: data.data.success_rate || 0,
          activePositions: data.data.active_positions || 0,
          gasOptimized: data.data.gas_optimized || 0,
          mevProtection: data.data.mev_protection || 0
        });
        setIsConnected(true);
        setApiError(null);
      }
    } catch (error) {
      console.error('Error fetching metrics:', error);
      setApiError('Unable to connect to real data API');
      setIsConnected(false);
    }
  };

  // Fetch opportunities from real data API
  const fetchOpportunities = async () => {
    try {
      const response = await fetch(`${API_URL}/api/opportunities`);
      if (!response.ok) throw new Error('Failed to fetch opportunities');
      const data = await response.json();
      
      if (data.success) {
        setOpportunities(data.data);
      }
    } catch (error) {
      console.error('Error fetching opportunities:', error);
    }
  };

  // Fetch transactions from real data API
  const fetchTransactions = async () => {
    try {
      const response = await fetch(`${API_URL}/api/transactions`);
      if (!response.ok) throw new Error('Failed to fetch transactions');
      const data = await response.json();
      
      if (data.success) {
        setTransactionHistory(data.data);
      }
    } catch (error) {
      console.error('Error fetching transactions:', error);
    }
  };

  // Fetch chart data from real data API
  const fetchChartData = async () => {
    try {
      const response = await fetch(`${API_URL}/api/chart-data`);
      if (!response.ok) throw new Error('Failed to fetch chart data');
      const data = await response.json();
      
      if (data.success) {
        setChartData(data.data);
      }
    } catch (error) {
      console.error('Error fetching chart data:', error);
    }
  };

  // Fetch DEX distribution from real data API
  const fetchDexDistribution = async () => {
    try {
      const response = await fetch(`${API_URL}/api/dex-distribution`);
      if (!response.ok) throw new Error('Failed to fetch DEX distribution');
      const data = await response.json();
      
      if (data.success) {
        setPieData(data.data);
      }
    } catch (error) {
      console.error('Error fetching DEX distribution:', error);
    }
  };

  // Initial data fetch
  useEffect(() => {
    const fetchAllData = async () => {
      setLoading(true);
      await Promise.all([
        fetchMetrics(),
        fetchChartData(),
        fetchDexDistribution(),
        fetchTransactions(),
        fetchOpportunities()
      ]);
      setLoading(false);
    };

    fetchAllData();

    // Set up polling for real-time updates
    const metricsInterval = setInterval(fetchMetrics, 3000);
    const transactionsInterval = setInterval(fetchTransactions, 5000);
    const opportunitiesInterval = setInterval(fetchOpportunities, 4000);

    return () => {
      clearInterval(metricsInterval);
      clearInterval(transactionsInterval);
      clearInterval(opportunitiesInterval);
    };
  }, []);

  // Handle refresh
  const handleRefresh = async () => {
    await Promise.all([
      fetchMetrics(),
      fetchChartData(),
      fetchDexDistribution(),
      fetchTransactions(),
      fetchOpportunities()
    ]);
  };

  // Navigation items
  const navigationItems = [
    { id: 'dashboard', icon: <BarChart3 size={20} />, label: 'Dashboard' },
    { id: 'arbitrage', icon: <Activity size={20} />, label: 'Arbitrage' },
    { id: 'flash-loans', icon: <Layers size={20} />, label: 'Flash Loans' },
    { id: 'ado-network', icon: <GitBranch size={20} />, label: 'ADO Network' },
    { id: 'transactions', icon: <FileText size={20} />, label: 'Transaction History' },
    { id: 'risk', icon: <Shield size={20} />, label: 'Risk Management' },
    { id: 'ai-models', icon: <Brain size={20} />, label: 'AI Models' },
    { id: 'deployments', icon: <Cloud size={20} />, label: 'Deployments' },
    { id: 'settings', icon: <Settings size={20} />, label: 'Settings' }
  ];

  const radarData = [
    { subject: 'Speed', A: 95, fullMark: 100 },
    { subject: 'Profit', A: 88, fullMark: 100 },
    { subject: 'Risk', A: 92, fullMark: 100 },
    { subject: 'Volume', A: 85, fullMark: 100 },
    { subject: 'Efficiency', A: 97, fullMark: 100 },
    { subject: 'MEV Protection', A: 100, fullMark: 100 }
  ];

  const renderChart = () => {
    switch (selectedChart) {
      case 'area':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={chartData}>
              <defs>
                <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#8B5CF6" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="#8B5CF6" stopOpacity={0}/>
                </linearGradient>
                <linearGradient id="colorProfit" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#10B981" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="#10B981" stopOpacity={0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
              <XAxis dataKey="name" stroke="#6B7280" />
              <YAxis stroke="#6B7280" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'rgba(255, 255, 255, 0.95)', 
                  borderRadius: '12px',
                  border: 'none',
                  boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)'
                }} 
              />
              <Area type="monotone" dataKey="value" stroke="#8B5CF6" fillOpacity={1} fill="url(#colorValue)" />
              <Area type="monotone" dataKey="profit" stroke="#10B981" fillOpacity={1} fill="url(#colorProfit)" />
            </AreaChart>
          </ResponsiveContainer>
        );
      case 'bar':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
              <XAxis dataKey="name" stroke="#6B7280" />
              <YAxis stroke="#6B7280" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'rgba(255, 255, 255, 0.95)', 
                  borderRadius: '12px',
                  border: 'none',
                  boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)'
                }} 
              />
              <Bar dataKey="volume" fill="#8B5CF6" radius={[8, 8, 0, 0]} />
              <Bar dataKey="profit" fill="#10B981" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        );
      case 'line':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
              <XAxis dataKey="name" stroke="#6B7280" />
              <YAxis stroke="#6B7280" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'rgba(255, 255, 255, 0.95)', 
                  borderRadius: '12px',
                  border: 'none',
                  boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)'
                }} 
              />
              <Line type="monotone" dataKey="efficiency" stroke="#8B5CF6" strokeWidth={3} dot={{ r: 4 }} />
              <Line type="monotone" dataKey="profit" stroke="#10B981" strokeWidth={3} dot={{ r: 4 }} />
            </LineChart>
          </ResponsiveContainer>
        );
      default:
        return null;
    }
  };

  // Render different content based on active tab
  const renderContent = () => {
    switch (activeTab) {
      case 'arbitrage':
        return (
          <div className="p-6">
            <h2 className="text-2xl font-bold mb-6">Live Arbitrage Opportunities</h2>
            <div className="grid gap-4">
              {opportunities.map((opp, index) => (
                <motion.div
                  key={opp.id || `opp-${index}`}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg border border-gray-100 dark:border-gray-700"
                >
                  <div className="flex items-center justify-between mb-4">
                    <div>
                      <h3 className="text-lg font-semibold">{opp.pair}</h3>
                      <p className="text-sm text-gray-500">
                        {opp.buy_exchange} → {opp.sell_exchange}
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="text-2xl font-bold text-green-500">
                        {opp.spread}%
                      </p>
                      <p className="text-sm text-gray-500">
                        Profit: ${opp.profit}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-500">
                      Volume: ${opp.volume?.toLocaleString()}
                    </span>
                    <span className="text-sm text-gray-500">
                      Confidence: {opp.confidence}%
                    </span>
                  </div>
                  <div className="mt-3 flex items-center justify-between">
                    <span className="text-xs text-gray-400">
                      Gas: ${opp.gas_estimate} | Risk: {opp.risk_score}
                    </span>
                    <button 
                      data-opp-id={opp.id}
                      onClick={() => executeArbitrage(opp)}
                      className="px-3 py-1 bg-purple-500 text-white text-xs rounded-lg hover:bg-purple-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      Execute
                    </button>
                  </div>
                </motion.div>
              ))}
            </div>
          </div>
        );
      
      case 'transactions':
        return (
          <div className="p-6">
            <h2 className="text-2xl font-bold mb-6">Transaction History</h2>
            <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg overflow-hidden">
              <table className="w-full">
                <thead className="bg-gray-50 dark:bg-gray-700">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Type
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Pair
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Profit
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Status
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Time
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200 dark:divide-gray-600">
                  {transactionHistory.map((tx) => (
                    <tr key={tx.id || tx.hash}>
                      <td className="px-6 py-4 whitespace-nowrap text-sm">
                        {tx.type}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm">
                        {tx.pair}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-green-500">
                        +${tx.profit}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                          tx.status === 'success' 
                            ? 'bg-green-100 text-green-800' 
                            : 'bg-yellow-100 text-yellow-800'
                        }`}>
                          {tx.status}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {new Date(tx.timestamp).toLocaleString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        );

      case 'flash-loans':
        return (
          <div className="p-6">
            <h2 className="text-2xl font-bold mb-6">Flash Loan Management</h2>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <h3 className="text-lg font-semibold mb-4">Available Flash Loans</h3>
                <div className="space-y-3">
                  {['Aave', 'dYdX', 'Compound'].map((protocol) => (
                    <div key={protocol} className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-700 rounded-lg">
                      <span className="font-medium">{protocol}</span>
                      <div className="text-right">
                        <div className="text-sm text-green-500">Available</div>
                        <div className="text-xs text-gray-500">0.09% fee</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <h3 className="text-lg font-semibold mb-4">Flash Loan Strategies</h3>
                <div className="space-y-3">
                  {['Arbitrage', 'Liquidation', 'Collateral Swap'].map((strategy) => (
                    <div key={strategy} className="p-3 bg-gray-50 dark:bg-gray-700 rounded-lg">
                      <div className="font-medium">{strategy}</div>
                      <div className="text-sm text-gray-500">Automated execution available</div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        );

      case 'ado-network':
        return (
          <div className="p-6">
            <h2 className="text-2xl font-bold mb-6">Andromeda ADO Network</h2>
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <h3 className="text-lg font-semibold mb-4">Active ADOs</h3>
                <div className="space-y-3">
                  {['Conditional Splitter', 'CW20 Exchange', 'Merkle Airdrop', 'Vesting'].map((ado) => (
                    <div key={ado} className="flex items-center justify-between">
                      <span className="text-sm">{ado}</span>
                      <span className="w-2 h-2 bg-green-500 rounded-full"></span>
                    </div>
                  ))}
                </div>
              </div>
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <h3 className="text-lg font-semibold mb-4">Cross-Chain Status</h3>
                <div className="space-y-3">
                  {['Ethereum', 'Polygon', 'BSC', 'Cosmos'].map((chain) => (
                    <div key={chain} className="flex items-center justify-between">
                      <span className="text-sm">{chain}</span>
                      <span className="text-xs text-green-500">Connected</span>
                    </div>
                  ))}
                </div>
              </div>
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <h3 className="text-lg font-semibold mb-4">IBC Channels</h3>
                <div className="space-y-3">
                  <div className="text-2xl font-bold text-purple-500">12</div>
                  <div className="text-sm text-gray-500">Active channels</div>
                  <div className="text-xs text-green-500">All operational</div>
                </div>
              </div>
            </div>
          </div>
        );

      case 'risk':
        return (
          <div className="p-6">
            <h2 className="text-2xl font-bold mb-6">Risk Management</h2>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <h3 className="text-lg font-semibold mb-4">Portfolio Risk Metrics</h3>
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <span>Value at Risk (VaR)</span>
                    <span className="text-red-500 font-semibold">$2,450</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span>Max Drawdown</span>
                    <span className="text-orange-500 font-semibold">-3.2%</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span>Sharpe Ratio</span>
                    <span className="text-green-500 font-semibold">2.34</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span>Risk Score</span>
                    <span className="text-yellow-500 font-semibold">Medium</span>
                  </div>
                </div>
              </div>
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <h3 className="text-lg font-semibold mb-4">Position Limits</h3>
                <div className="space-y-4">
                  <div>
                    <div className="flex justify-between mb-1">
                      <span className="text-sm">Max Position Size</span>
                      <span className="text-sm">$25,000</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div className="bg-purple-500 h-2 rounded-full" style={{width: '68%'}}></div>
                    </div>
                  </div>
                  <div>
                    <div className="flex justify-between mb-1">
                      <span className="text-sm">Daily Trade Limit</span>
                      <span className="text-sm">14/20</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div className="bg-green-500 h-2 rounded-full" style={{width: '70%'}}></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        );

      case 'ai-models':
        return (
          <div className="p-6">
            <h2 className="text-2xl font-bold mb-6">AI Model Performance</h2>
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <h3 className="text-lg font-semibold mb-4">Sentiment Analysis</h3>
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span>Accuracy</span>
                    <span className="text-green-500 font-semibold">94.2%</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span>Predictions Today</span>
                    <span className="font-semibold">1,247</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span>Status</span>
                    <span className="text-green-500">Active</span>
                  </div>
                </div>
              </div>
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <h3 className="text-lg font-semibold mb-4">Pattern Recognition</h3>
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span>Accuracy</span>
                    <span className="text-green-500 font-semibold">91.8%</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span>Patterns Detected</span>
                    <span className="font-semibold">342</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span>Status</span>
                    <span className="text-green-500">Active</span>
                  </div>
                </div>
              </div>
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <h3 className="text-lg font-semibold mb-4">Whale Detection</h3>
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span>Accuracy</span>
                    <span className="text-green-500 font-semibold">89.5%</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span>Alerts Today</span>
                    <span className="font-semibold">23</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span>Status</span>
                    <span className="text-green-500">Active</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        );

      case 'deployments':
        return (
          <div className="p-6">
            <h2 className="text-2xl font-bold mb-6">Smart Contract Deployments</h2>
            <div className="space-y-4">
              {[
                { name: 'Flash Arbitrage Contract', network: 'Ethereum', status: 'Active', address: '0x1234...5678' },
                { name: 'Conditional Splitter ADO', network: 'Cosmos', status: 'Active', address: 'cosmos1abc...def' },
                { name: 'CW20 Exchange ADO', network: 'Cosmos', status: 'Active', address: 'cosmos1xyz...123' },
                { name: 'Risk Manager Contract', network: 'Polygon', status: 'Pending', address: '0xabcd...efgh' }
              ].map((contract, index) => (
                <div key={`${contract.name}-${index}`} className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="text-lg font-semibold">{contract.name}</h3>
                      <p className="text-sm text-gray-500">{contract.network}</p>
                    </div>
                    <div className="text-right">
                      <span className={`px-3 py-1 rounded-full text-xs font-semibold ${
                        contract.status === 'Active' 
                          ? 'bg-green-100 text-green-800' 
                          : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {contract.status}
                      </span>
                      <p className="text-xs text-gray-500 mt-1">{contract.address}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        );

      case 'settings':
        return (
          <div className="p-6">
            <h2 className="text-2xl font-bold mb-6">System Settings</h2>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <h3 className="text-lg font-semibold mb-4">Trading Parameters</h3>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium mb-2">Max Position Size</label>
                    <input type="number" className="w-full p-2 border rounded-lg" defaultValue="25000" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-2">Slippage Tolerance (%)</label>
                    <input type="number" className="w-full p-2 border rounded-lg" defaultValue="0.5" step="0.1" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-2">Gas Price Limit (Gwei)</label>
                    <input type="number" className="w-full p-2 border rounded-lg" defaultValue="50" />
                  </div>
                </div>
              </div>
              <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg">
                <h3 className="text-lg font-semibold mb-4">Notifications</h3>
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <span>Arbitrage Alerts</span>
                    <input type="checkbox" className="toggle" defaultChecked />
                  </div>
                  <div className="flex items-center justify-between">
                    <span>Risk Warnings</span>
                    <input type="checkbox" className="toggle" defaultChecked />
                  </div>
                  <div className="flex items-center justify-between">
                    <span>Trade Confirmations</span>
                    <input type="checkbox" className="toggle" defaultChecked />
                  </div>
                  <div className="flex items-center justify-between">
                    <span>System Updates</span>
                    <input type="checkbox" className="toggle" />
                  </div>
                </div>
              </div>
            </div>
          </div>
        );

      case 'dashboard':
      default:
        return (
          <motion.div
            variants={containerVariants}
            initial="hidden"
            animate="visible"
            className="p-6"
          >
            {/* API Connection Status */}
            {apiError && (
              <div className="mb-4 p-4 bg-yellow-100 border border-yellow-400 text-yellow-700 rounded-lg">
                <p className="font-semibold">API Connection Issue</p>
                <p className="text-sm">{apiError} - Showing demo data</p>
              </div>
            )}

            {/* Metrics Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4 mb-6">
              <MetricCard
                title="Total Volume"
                value={realtimeData.totalVolume}
                change={12.5}
                icon={<DollarSign className="text-purple-600" size={24} />}
                color="bg-purple-600"
                prefix="$"
              />
              <MetricCard
                title="Total Profit"
                value={realtimeData.totalProfit}
                change={8.3}
                icon={<TrendingUp className="text-green-600" size={24} />}
                color="bg-green-600"
                prefix="$"
              />
              <MetricCard
                title="Success Rate"
                value={realtimeData.successRate.toFixed(1)}
                change={2.1}
                icon={<CheckCircle className="text-blue-600" size={24} />}
                color="bg-blue-600"
                suffix="%"
              />
              <MetricCard
                title="Active Positions"
                value={realtimeData.activePositions}
                change={-5.2}
                icon={<Activity className="text-orange-600" size={24} />}
                color="bg-orange-600"
              />
              <MetricCard
                title="Gas Optimized"
                value={realtimeData.gasOptimized.toFixed(1)}
                change={3.7}
                icon={<Zap className="text-yellow-600" size={24} />}
                color="bg-yellow-600"
                suffix="%"
              />
              <MetricCard
                title="MEV Protection"
                value={realtimeData.mevProtection}
                change={0}
                icon={<Shield className="text-red-600" size={24} />}
                color="bg-red-600"
                suffix="%"
              />
            </div>

            {/* Charts Section */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
              {/* Main Chart */}
              <motion.div
                variants={itemVariants}
                className="lg:col-span-2 bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-lg"
              >
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                    Performance Overview
                  </h3>
                  <div className="flex gap-2">
                    {[
                      { type: 'area', icon: <BarChart3 size={20} /> },
                      { type: 'bar', icon: <BarChart3 size={20} /> },
                      { type: 'line', icon: <LineChartIcon size={20} /> }
                    ].map((chart) => (
                      <button
                        key={chart.type}
                        onClick={() => setSelectedChart(chart.type)}
                        className={`p-2 rounded-lg transition-colors ${
                          selectedChart === chart.type
                            ? 'bg-purple-100 dark:bg-purple-900 text-purple-600 dark:text-purple-400'
                            : 'hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-600 dark:text-gray-400'
                        }`}
                      >
                        {chart.icon}
                      </button>
                    ))}
                  </div>
                </div>
                {renderChart()}
              </motion.div>

              {/* Pie Chart */}
              <motion.div
                variants={itemVariants}
                className="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-lg"
              >
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                  DEX Distribution
                </h3>
                <ResponsiveContainer width="100%" height={250}>
                  <PieChart>
                    <Pie
                      data={pieData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={90}
                      paddingAngle={5}
                      dataKey="value"
                    >
                      {pieData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
                <div className="mt-4 space-y-2">
                  {pieData.map((item, index) => (
                    <div key={index} className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <div className={`w-3 h-3 rounded-full`} style={{ backgroundColor: item.color }} />
                        <span className="text-sm text-gray-600 dark:text-gray-400">{item.name}</span>
                      </div>
                      <span className="text-sm font-semibold text-gray-900 dark:text-white">
                        {item.value}%
                      </span>
                    </div>
                  ))}
                </div>
              </motion.div>
            </div>

            {/* Bottom Section */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Transaction History */}
              <motion.div
                variants={itemVariants}
                className="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-lg"
              >
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                    Recent Transactions
                  </h3>
                  <span className="text-sm text-gray-500 dark:text-gray-400 flex items-center">
                    {isConnected ? 'Live' : 'Demo'}
                    <motion.span
                      animate={{ opacity: [1, 0, 1] }}
                      transition={{ duration: 2, repeat: Infinity }}
                      className={`ml-2 inline-block w-2 h-2 ${isConnected ? 'bg-green-500' : 'bg-yellow-500'} rounded-full`}
                    />
                  </span>
                </div>
                <div className="space-y-3 max-h-96 overflow-y-auto">
                  {transactionHistory.map((tx, index) => (
                    <motion.div
                      key={tx.id || tx.hash}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: index * 0.1 }}
                      className="p-3 bg-gray-50 dark:bg-gray-700 rounded-lg"
                    >
                      <div className="flex items-center justify-between mb-2">
                        <div className="flex items-center gap-2">
                          <div className={`w-2 h-2 rounded-full ${
                            tx.status === 'success' ? 'bg-green-500' : 'bg-yellow-500'
                          }`} />
                          <span className="text-sm font-medium text-gray-900 dark:text-white">
                            {tx.pair}
                          </span>
                          {tx.mev_protected && (
                            <Shield className="text-purple-500" size={14} />
                          )}
                        </div>
                        <span className="text-sm font-semibold text-green-600 dark:text-green-400">
                          +${tx.profit}
                        </span>
                      </div>
                      <div className="flex items-center justify-between text-xs text-gray-500 dark:text-gray-400">
                        <span>{tx.type}</span>
                        <span>{new Date(tx.timestamp).toLocaleTimeString()}</span>
                      </div>
                    </motion.div>
                  ))}
                </div>
              </motion.div>

              {/* Radar Chart - Performance Metrics */}
              <motion.div
                variants={itemVariants}
                className="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-lg"
              >
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                  System Performance
                </h3>
                <ResponsiveContainer width="100%" height={350}>
                  <RadarChart data={radarData}>
                    <PolarGrid stroke="#E5E7EB" />
                    <PolarAngleAxis dataKey="subject" stroke="#6B7280" />
                    <PolarRadiusAxis angle={90} domain={[0, 100]} stroke="#6B7280" />
                    <Radar
                      name="Performance"
                      dataKey="A"
                      stroke="#8B5CF6"
                      fill="#8B5CF6"
                      fillOpacity={0.6}
                    />
                    <Tooltip />
                  </RadarChart>
                </ResponsiveContainer>
              </motion.div>
            </div>
          </motion.div>
        );
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-purple-50 to-blue-50 dark:from-gray-900 dark:to-gray-800 flex items-center justify-center">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
          className="w-16 h-16 border-4 border-purple-500 border-t-transparent rounded-full"
        />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 to-blue-50 dark:from-gray-900 dark:to-gray-800">
      {/* Mobile Sidebar Toggle */}
      <motion.button
        whileTap={{ scale: 0.95 }}
        onClick={() => setSidebarOpen(!sidebarOpen)}
        className="lg:hidden fixed top-4 left-4 z-50 p-3 bg-white dark:bg-gray-800 rounded-xl shadow-lg"
      >
        {sidebarOpen ? <X size={24} /> : <Menu size={24} />}
      </motion.button>

      {/* Sidebar */}
      <AnimatePresence>
        {(sidebarOpen || window.innerWidth >= 1024) && (
          <motion.aside
            initial={{ x: -300 }}
            animate={{ x: 0 }}
            exit={{ x: -300 }}
            className="fixed left-0 top-0 h-full w-72 bg-white dark:bg-gray-800 shadow-2xl z-40 overflow-y-auto"
          >
            <div className="p-6">
              <div className="flex items-center gap-3 mb-8">
                <motion.div
                  animate={{ rotate: 360 }}
                  transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
                  className="w-10 h-10 bg-gradient-to-r from-purple-500 to-blue-500 rounded-xl flex items-center justify-center"
                >
                  <Zap className="text-white" size={24} />
                </motion.div>
                <h1 className="text-2xl font-bold bg-gradient-to-r from-purple-600 to-blue-600 bg-clip-text text-transparent">
                  Nexus Protocol
                </h1>
              </div>

              <nav className="space-y-2">
                {navigationItems.map((item) => (
                  <motion.button
                    key={item.id}
                    whileHover={{ x: 5 }}
                    whileTap={{ scale: 0.98 }}
                    onClick={() => {
                      setActiveTab(item.id);
                      if (window.innerWidth < 1024) {
                        setSidebarOpen(false);
                      }
                    }}
                    className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-colors ${
                      activeTab === item.id
                        ? 'bg-gradient-to-r from-purple-500 to-blue-500 text-white' 
                        : 'hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300'
                    }`}
                  >
                    {item.icon}
                    <span className="font-medium">{item.label}</span>
                    {activeTab === item.id && <ChevronRight className="ml-auto" size={16} />}
                  </motion.button>
                ))}
              </nav>

              <div className="mt-8 p-4 bg-gradient-to-r from-purple-500 to-blue-500 rounded-xl text-white">
                <h3 className="font-semibold mb-2">Pro Features</h3>
                <p className="text-sm opacity-90 mb-3">Unlock advanced strategies and priority execution</p>
                <motion.button
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  className="w-full py-2 bg-white text-purple-600 rounded-lg font-semibold"
                >
                  Upgrade Now
                </motion.button>
              </div>
            </div>
          </motion.aside>
        )}
      </AnimatePresence>

      {/* Main Content */}
      <div className={`${sidebarOpen || window.innerWidth >= 1024 ? 'lg:ml-72' : ''} transition-all duration-300`}>
        {/* Header */}
        <header className="bg-white dark:bg-gray-800 shadow-sm border-b border-gray-200 dark:border-gray-700">
          <div className="px-6 py-4 flex items-center justify-between">
            <div>
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
                {navigationItems.find(item => item.id === activeTab)?.label || 'Dashboard'}
              </h2>
              <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                {activeTab === 'dashboard' && 'Real-time arbitrage monitoring and analytics'}
                {activeTab === 'arbitrage' && 'Active arbitrage opportunities'}
                {activeTab === 'transactions' && 'Complete transaction history'}
                {activeTab === 'flash-loans' && 'Flash loan management'}
                {activeTab === 'ado-network' && 'Andromeda ADO network status'}
                {activeTab === 'risk' && 'Risk management and controls'}
                {activeTab === 'ai-models' && 'AI model performance'}
                {activeTab === 'deployments' && 'Smart contract deployments'}
                {activeTab === 'settings' && 'System configuration'}
              </p>
            </div>
            
            <div className="flex items-center gap-4">
              {/* Timeframe Selector - only show on dashboard */}
              {activeTab === 'dashboard' && (
                <div className="flex bg-gray-100 dark:bg-gray-700 rounded-lg p-1">
                  {['1h', '24h', '7d', '30d'].map((tf) => (
                    <button
                      key={tf}
                      onClick={() => setSelectedTimeframe(tf)}
                      className={`px-3 py-1 rounded-md text-sm font-medium transition-colors ${
                        selectedTimeframe === tf
                          ? 'bg-white dark:bg-gray-600 text-purple-600 dark:text-purple-400 shadow-sm'
                          : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white'
                      }`}
                    >
                      {tf}
                    </button>
                  ))}
                </div>
              )}
              
              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={handleRefresh}
                className="p-2 bg-purple-100 dark:bg-purple-900 text-purple-600 dark:text-purple-400 rounded-lg"
              >
                <RefreshCw size={20} />
              </motion.button>
            </div>
          </div>
        </header>

        {/* Render content based on active tab */}
        {renderContent()}
      </div>
    </div>
  );
};

export default IntelligentDashboard;
