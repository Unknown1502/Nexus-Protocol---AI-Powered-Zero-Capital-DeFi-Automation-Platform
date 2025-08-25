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
  Cloud, GitBranch, FileText, RefreshCw, Wallet
} from 'lucide-react';

// Extend Window interface for Ethereum
declare global {
  interface Window {
    ethereum?: {
      request: (args: { method: string; params?: any[] }) => Promise<any>;
      isMetaMask?: boolean;
    };
  }
}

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

// Utility function to format numbers properly
const formatNumber = (num: number, prefix: string = '', suffix: string = ''): string => {
  if (num === 0) return `${prefix}0${suffix}`;
  
  if (num >= 1000000000) {
    return `${prefix}${(num / 1000000000).toFixed(1)}B${suffix}`;
  } else if (num >= 1000000) {
    return `${prefix}${(num / 1000000).toFixed(1)}M${suffix}`;
  } else if (num >= 1000) {
    return `${prefix}${(num / 1000).toFixed(1)}K${suffix}`;
  } else if (num >= 1) {
    return `${prefix}${num.toFixed(2)}${suffix}`;
  } else {
    return `${prefix}${num.toFixed(4)}${suffix}`;
  }
};

interface MetricCardProps {
  title: string;
  value: number;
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
      className="bg-white dark:bg-gray-800 rounded-2xl p-4 shadow-lg border border-gray-100 dark:border-gray-700 min-h-[140px]"
    >
      <div className="flex items-center justify-between mb-3">
        <div className={`p-2 rounded-xl ${color} bg-opacity-10`}>
          {icon}
        </div>
        <motion.div 
          className={`flex items-center gap-1 text-xs font-semibold ${
            isPositive ? 'text-green-500' : 'text-red-500'
          }`}
        >
          {isPositive ? <TrendingUp size={12} /> : <TrendingDown size={12} />}
          {Math.abs(change)}%
        </motion.div>
      </div>
      <h3 className="text-gray-600 dark:text-gray-400 text-xs font-medium mb-2 truncate">
        {title}
      </h3>
      <p className="text-xl font-bold text-gray-900 dark:text-white truncate">
        {formatNumber(value, prefix, suffix)}
      </p>
    </motion.div>
  );
};

const PolishedDashboard: React.FC = () => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [selectedTimeframe, setSelectedTimeframe] = useState('24h');
  const [selectedChart, setSelectedChart] = useState('area');
  const [loading, setLoading] = useState(true);
  const [transactionHistory, setTransactionHistory] = useState<any[]>([]);
  const [opportunities, setOpportunities] = useState<any[]>([]);
  
  // Wallet connection state
  const [walletConnected, setWalletConnected] = useState(false);
  const [walletAddress, setWalletAddress] = useState<string | null>(null);
  const [walletBalance, setWalletBalance] = useState<number>(0);
  
  // Real-time data from API
  const [realtimeData, setRealtimeData] = useState({
    totalVolume: 1423059,
    totalProfit: 20403.63,
    successRate: 95.5,
    activePositions: 14,
    gasOptimized: 89.0,
    mevProtection: 100
  });

  const [chartData, setChartData] = useState<any[]>([]);
  const [pieData, setPieData] = useState<any[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const [apiError, setApiError] = useState<string | null>(null);

  // API Base URL
  const API_URL = 'http://localhost:8001';

  // Wallet connection functions
  const connectWallet = async () => {
    try {
      if (typeof window.ethereum !== 'undefined') {
        const accounts = await window.ethereum.request({ method: 'eth_requestAccounts' });
        if (accounts.length > 0) {
          setWalletConnected(true);
          setWalletAddress(accounts[0]);
          
          // Get balance
          const balance = await window.ethereum.request({
            method: 'eth_getBalance',
            params: [accounts[0], 'latest']
          });
          setWalletBalance(parseFloat(balance) / Math.pow(10, 18)); // Convert from wei to ETH
        }
      } else {
        setApiError('MetaMask not detected. Please install MetaMask to connect your wallet.');
      }
    } catch (error) {
      console.error('Error connecting wallet:', error);
      setApiError('Failed to connect wallet. Please try again.');
    }
  };

  const disconnectWallet = () => {
    setWalletConnected(false);
    setWalletAddress(null);
    setWalletBalance(0);
  };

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
          amount: Math.min(opportunity.volume || 1000, 5000),
          slippage_tolerance: 0.005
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
        
        await fetchMetrics();
        await fetchTransactions();
        
        console.log('Arbitrage executed successfully:', result);
      } else {
        throw new Error(result.message || 'Execution failed');
      }
    } catch (error) {
      console.error('Error executing arbitrage:', error);
      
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
      
      setApiError(`Execution failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
      setTimeout(() => setApiError(null), 5000);
    }
  };

  // Fetch metrics from API
  const fetchMetrics = async () => {
    try {
      const response = await fetch(`${API_URL}/api/metrics`);
      if (!response.ok) throw new Error('Failed to fetch metrics');
      const data = await response.json();
      
      if (data.success) {
        setRealtimeData({
          totalVolume: data.data.total_volume || 1423059,
          totalProfit: data.data.total_profit || 20403.63,
          successRate: data.data.success_rate || 95.5,
          activePositions: data.data.active_positions || 14,
          gasOptimized: data.data.gas_optimized || 89.0,
          mevProtection: data.data.mev_protection || 100
        });
        setIsConnected(true);
        setApiError(null);
      }
    } catch (error) {
      console.error('Error fetching metrics:', error);
      setApiError('Unable to connect to API - showing demo data');
      setIsConnected(false);
    }
  };

  // Fetch opportunities from API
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
      // Set demo opportunities
      setOpportunities([
        {
          id: 'demo-1',
          pair: 'ETH/USDT',
          buy_exchange: 'Binance',
          sell_exchange: 'Coinbase',
          spread: 1.25,
          profit: 187,
          volume: 15000,
          confidence: 92,
          gas_estimate: 35,
          risk_score: 'Low'
        },
        {
          id: 'demo-2',
          pair: 'BTC/USDC',
          buy_exchange: 'Kraken',
          sell_exchange: 'FTX',
          spread: 2.1,
          profit: 483,
          volume: 25000,
          confidence: 88,
          gas_estimate: 42,
          risk_score: 'Medium'
        }
      ]);
    }
  };

  // Fetch transactions from API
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
      // Set demo transactions
      setTransactionHistory([
        {
          id: 'tx-1',
          type: 'arbitrage',
          pair: 'ETH/USDT',
          profit: 245,
          status: 'success',
          timestamp: new Date().toISOString(),
          mev_protected: true
        },
        {
          id: 'tx-2',
          type: 'flash_loan',
          pair: 'BTC/USDC',
          profit: 389,
          status: 'success',
          timestamp: new Date(Date.now() - 300000).toISOString(),
          mev_protected: true
        }
      ]);
    }
  };

  // Fetch chart data from API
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
      // Set demo chart data
      setChartData([
        { name: '00:00', value: 2400, profit: 240, volume: 12000, efficiency: 88 },
        { name: '04:00', value: 1398, profit: 139, volume: 8500, efficiency: 92 },
        { name: '08:00', value: 9800, profit: 980, volume: 18000, efficiency: 95 },
        { name: '12:00', value: 3908, profit: 390, volume: 15000, efficiency: 89 },
        { name: '16:00', value: 4800, profit: 480, volume: 22000, efficiency: 94 },
        { name: '20:00', value: 3800, profit: 380, volume: 16000, efficiency: 91 }
      ]);
    }
  };

  // Fetch DEX distribution from API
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
      // Set demo pie data
      setPieData([
        { name: 'Uniswap', value: 35, color: '#FF6B6B' },
        { name: 'SushiSwap', value: 25, color: '#4ECDC4' },
        { name: 'PancakeSwap', value: 20, color: '#45B7D1' },
        { name: 'Curve', value: 12, color: '#96CEB4' },
        { name: 'Others', value: 8, color: '#FFEAA7' }
      ]);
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
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold">Live Arbitrage Opportunities</h2>
              <div className="flex items-center gap-2">
                <span className="text-sm text-gray-500">Auto-refresh every 4s</span>
                <motion.div
                  animate={{ opacity: [1, 0, 1] }}
                  transition={{ duration: 2, repeat: Infinity }}
                  className="w-2 h-2 bg-green-500 rounded-full"
                />
              </div>
            </div>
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
                      Volume: {formatNumber(opp.volume || 0, '$')}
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
                      className="px-4 py-2 bg-purple-500 text-white text-sm rounded-lg hover:bg-purple-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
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
                <p className="text-sm">{apiError}</p>
              </div>
            )}

            {/* Metrics Grid */}
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-6">
              <MetricCard
                title="Total Volume"
                value={realtimeData.totalVolume}
                change={12.5}
                icon={<DollarSign className="text-purple-600" size={20} />}
                color="bg-purple-600"
                prefix="$"
              />
              <MetricCard
                title="Total Profit"
                value={realtimeData.totalProfit}
                change={8.3}
                icon={<TrendingUp className="text-green-600" size={20} />}
                color="bg-green-600"
                prefix="$"
              />
              <MetricCard
                title="Success Rate"
                value={realtimeData.successRate}
                change={2.1}
                icon={<CheckCircle className="text-blue-600" size={20} />}
                color="bg-blue-600"
                suffix="%"
              />
              <MetricCard
                title="Active Positions"
                value={realtimeData.activePositions}
                change={-5.2}
                icon={<Activity className="text-orange-600" size={20} />}
                color="bg-orange-600"
              />
              <MetricCard
                title="Gas Optimized"
                value={realtimeData.gasOptimized}
                change={3.7}
                icon={<Zap className="text-yellow-600" size={20} />}
                color="bg-yellow-600"
                suffix="%"
              />
              <MetricCard
                title="MEV Protection"
                value={realtimeData.mevProtection}
                change={0}
                icon={<Shield className="text-red-600" size={20} />}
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
              </p>
            </div>
            
            <div className="flex items-center gap-4">
              {/* Wallet Connection */}
              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={walletConnected ? disconnectWallet : connectWallet}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  walletConnected
                    ? 'bg-green-100 dark:bg-green-900 text-green-700 dark:text-green-300'
                    : 'bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 hover:bg-blue-200 dark:hover:bg-blue-800'
                }`}
              >
                <Wallet size={16} />
                {walletConnected ? (
                  <span>
                    {walletAddress?.slice(0, 6)}...{walletAddress?.slice(-4)} 
                    ({walletBalance.toFixed(4)} ETH)
                  </span>
                ) : (
                  <span>Connect Wallet</span>
                )}
              </motion.button>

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

export default PolishedDashboard;
