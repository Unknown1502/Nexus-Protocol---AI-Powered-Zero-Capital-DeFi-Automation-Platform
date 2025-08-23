import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import axios from 'axios';
import { GradientBackground } from '../shared/GradientBackground';
import { LoadingState, ErrorState } from '../shared/LoadingState';
import { Sidebar } from './Sidebar';
import { MetricsRow } from './MetricsRow';
import { OverviewTab } from './TabContent/OverviewTab';
import { ConsciousnessTab } from './TabContent/ConsciousnessTab';
import { NetworkTab } from './TabContent/NetworkTab';
import { EntityNetworkTab } from './TabContent/EntityNetworkTab';
import { EntityChatTab } from './TabContent/EntityChatTab';
import { PulsarTab } from './TabContent/PulsarTab';
import { TradingTab } from './TabContent/TradingTab';
import { LayoutDashboard, Brain, Network, Bot, TrendingUp, MessageCircle, GitBranch } from 'lucide-react';

interface DashboardLayoutProps {}

export const DashboardLayout: React.FC<DashboardLayoutProps> = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [selectedNetwork, setSelectedNetwork] = useState('Andromeda Testnet');
  const [consciousnessMode, setConsciousnessMode] = useState('analytical');
  const [tradingPair, setTradingPair] = useState('ANDR/USDC');
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null);

  // Fetch data from API
  const fetchData = async () => {
    try {
      const response = await axios.get('/system/status');
      setData(response.data);
      setLastUpdate(new Date());
      setError(null);
    } catch (err) {
      console.error('Error fetching data:', err);
      setError('Failed to connect to consciousness network');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    
    if (autoRefresh) {
      const interval = setInterval(fetchData, 5000); // Update every 5 seconds
      return () => clearInterval(interval);
    }
  }, [autoRefresh]);

  const handleManualRefresh = () => {
    setLoading(true);
    fetchData();
  };

  const tabs = [
    { id: 'overview', label: 'Dashboard Overview', icon: <LayoutDashboard className="w-4 h-4" /> },
    { id: 'consciousness', label: 'Consciousness Engine', icon: <Brain className="w-4 h-4" /> },
    { id: 'entity-network', label: 'AI Entity Network', icon: <GitBranch className="w-4 h-4" /> },
    { id: 'entity-chat', label: 'Live Entity Chat', icon: <MessageCircle className="w-4 h-4" /> },
    { id: 'network', label: 'Cross-Chain Network', icon: <Network className="w-4 h-4" /> },
    { id: 'pulsar', label: 'Pulsar AI', icon: <Bot className="w-4 h-4" /> },
    { id: 'trading', label: 'Trading Performance', icon: <TrendingUp className="w-4 h-4" /> },
  ];

  // Calculate metrics from data
  const consciousnessLevel = data?.hivemind?.intelligence_metrics?.collective_iq || 0.85;
  const tradingAccuracy = data?.entities ? 
    Object.values(data.entities).reduce((acc: number, entity: any) => 
      acc + (entity.portfolio?.performance_metrics?.win_rate || 0), 0) / Object.keys(data.entities).length : 73;
  const hiveMindNodes = data?.hivemind?.entities_count || 12;
  const nctPrice = 0.0234; // Mock NCT price
  const priceChange24h = 5.67; // Mock price change

  if (loading && !data) {
    return (
      <GradientBackground>
        <div className="min-h-screen flex items-center justify-center">
          <LoadingState message="Connecting to Nexus consciousness network..." />
        </div>
      </GradientBackground>
    );
  }

  if (error && !data) {
    return (
      <GradientBackground>
        <div className="min-h-screen flex items-center justify-center">
          <ErrorState message={error} onRetry={handleManualRefresh} />
        </div>
      </GradientBackground>
    );
  }

  return (
    <GradientBackground>
      <div className="min-h-screen flex">
        {/* Sidebar */}
        <Sidebar
          selectedNetwork={selectedNetwork}
          setSelectedNetwork={setSelectedNetwork}
          consciousnessMode={consciousnessMode}
          setConsciousnessMode={setConsciousnessMode}
          tradingPair={tradingPair}
          setTradingPair={setTradingPair}
          autoRefresh={autoRefresh}
          setAutoRefresh={setAutoRefresh}
          onManualRefresh={handleManualRefresh}
        />

        {/* Main Content */}
        <div className="flex-1 p-8 overflow-y-auto">
          {/* Header */}
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-8"
          >
            <h1 className="text-4xl font-bold text-white mb-2 bg-gradient-to-r from-cyan-400 to-purple-400 bg-clip-text text-transparent">
              🌌 Nexus Financial Consciousness Protocol
            </h1>
            <p className="text-white/70">
              AI Consciousness meets Andromeda OS - Decentralized Trading with Emotional Intelligence
            </p>
            {lastUpdate && (
              <p className="text-sm text-green-400 mt-2">
                🟢 Live • Last updated: {lastUpdate.toLocaleTimeString()}
              </p>
            )}
          </motion.div>

          {/* Metrics Row */}
          <MetricsRow
            consciousnessLevel={consciousnessLevel}
            tradingAccuracy={tradingAccuracy}
            hiveMindNodes={hiveMindNodes}
            nctPrice={nctPrice}
            priceChange24h={priceChange24h}
          />

          {/* Tabs */}
          <div className="mb-6">
            <div className="flex space-x-1 bg-black/40 backdrop-blur-lg rounded-lg p-1">
              {tabs.map((tab) => (
                <motion.button
                  key={tab.id}
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex-1 flex items-center justify-center space-x-2 px-4 py-3 rounded-lg transition-all ${
                    activeTab === tab.id
                      ? 'bg-gradient-to-r from-cyan-500/20 to-purple-500/20 text-white border border-white/20'
                      : 'text-white/60 hover:text-white/80 hover:bg-white/5'
                  }`}
                >
                  {tab.icon}
                  <span className="font-medium">{tab.label}</span>
                </motion.button>
              ))}
            </div>
          </div>

          {/* Tab Content */}
          <AnimatePresence mode="wait">
            <motion.div
              key={activeTab}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.3 }}
            >
              {activeTab === 'overview' && (
                <OverviewTab
                  consciousnessData={data?.entities || {}}
                  performanceData={{
                    accuracy: tradingAccuracy,
                    profit: 72,
                    risk: 90,
                    efficiency: 78,
                    learning: 88
                  }}
                  adoStatus={data?.andromeda || {}}
                />
              )}
              {activeTab === 'consciousness' && (
                <ConsciousnessTab
                  componentsData={{}}
                  emotionalState={{}}
                  personalityProfile={{}}
                />
              )}
              {activeTab === 'entity-network' && (
                <EntityNetworkTab networkData={data} />
              )}
              {activeTab === 'entity-chat' && (
                <EntityChatTab chatData={data} />
              )}
              {activeTab === 'network' && (
                <NetworkTab
                  nodesData={{}}
                  ibcConnections={{}}
                  networkTopology={{}}
                />
              )}
              {activeTab === 'pulsar' && (
                <PulsarTab />
              )}
              {activeTab === 'trading' && (
                <TradingTab tradingData={data} />
              )}
            </motion.div>
          </AnimatePresence>
        </div>
      </div>
    </GradientBackground>
  );
};
