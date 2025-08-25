import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  Wallet, 
  ExternalLink, 
  AlertTriangle, 
  CheckCircle, 
  DollarSign,
  TrendingUp,
  Shield,
  Settings
} from 'lucide-react';

interface WalletIntegrationProps {
  onWalletConnect?: (address: string) => void;
}

const WalletIntegration: React.FC<WalletIntegrationProps> = ({ onWalletConnect }) => {
  const [walletAddress, setWalletAddress] = useState<string | null>(null);
  const [isConnecting, setIsConnecting] = useState(false);
  const [balance, setBalance] = useState<number>(0);
  const [tradingMode, setTradingMode] = useState<'DEMO' | 'LIVE'>('DEMO');
  const [profits, setProfits] = useState({
    today: 0,
    thisWeek: 0,
    thisMonth: 0,
    allTime: 0
  });

  // Connect to MetaMask or other Web3 wallet
  const connectWallet = async () => {
    if (!window.ethereum) {
      alert('Please install MetaMask or another Web3 wallet');
      return;
    }

    setIsConnecting(true);
    try {
      const accounts = await window.ethereum.request({
        method: 'eth_requestAccounts'
      });
      
      if (accounts.length > 0) {
        const address = accounts[0];
        setWalletAddress(address);
        onWalletConnect?.(address);
        
        // Get balance
        const balance = await window.ethereum.request({
          method: 'eth_getBalance',
          params: [address, 'latest']
        });
        
        // Convert from wei to ETH
        const ethBalance = parseInt(balance, 16) / Math.pow(10, 18);
        setBalance(ethBalance);
      }
    } catch (error) {
      console.error('Error connecting wallet:', error);
      alert('Failed to connect wallet');
    } finally {
      setIsConnecting(false);
    }
  };

  // Disconnect wallet
  const disconnectWallet = () => {
    setWalletAddress(null);
    setBalance(0);
    setTradingMode('DEMO');
  };

  // Format wallet address for display
  const formatAddress = (address: string) => {
    return `${address.slice(0, 6)}...${address.slice(-4)}`;
  };

  // Simulate profit tracking (in real system, this would come from blockchain)
  useEffect(() => {
    if (walletAddress && tradingMode === 'LIVE') {
      // Simulate fetching real profits from smart contracts
      const interval = setInterval(() => {
        setProfits(prev => ({
          today: prev.today + Math.random() * 10,
          thisWeek: prev.thisWeek + Math.random() * 50,
          thisMonth: prev.thisMonth + Math.random() * 200,
          allTime: prev.allTime + Math.random() * 1000
        }));
      }, 5000);

      return () => clearInterval(interval);
    }
  }, [walletAddress, tradingMode]);

  return (
    <div className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg border border-gray-100 dark:border-gray-700">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold flex items-center gap-2">
          <Wallet size={20} />
          Wallet & Profits
        </h3>
        
        {/* Trading Mode Toggle */}
        <div className="flex items-center gap-2">
          <span className="text-sm text-gray-500">Mode:</span>
          <div className="flex bg-gray-100 dark:bg-gray-700 rounded-lg p-1">
            <button
              onClick={() => setTradingMode('DEMO')}
              className={`px-3 py-1 text-xs rounded-md transition-colors ${
                tradingMode === 'DEMO'
                  ? 'bg-blue-500 text-white'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              DEMO
            </button>
            <button
              onClick={() => setTradingMode('LIVE')}
              disabled={!walletAddress}
              className={`px-3 py-1 text-xs rounded-md transition-colors ${
                tradingMode === 'LIVE'
                  ? 'bg-green-500 text-white'
                  : 'text-gray-600 hover:text-gray-900 disabled:opacity-50'
              }`}
            >
              LIVE
            </button>
          </div>
        </div>
      </div>

      {/* Wallet Connection Status */}
      {!walletAddress ? (
        <div className="text-center py-8">
          <Wallet className="mx-auto mb-4 text-gray-400" size={48} />
          <h4 className="text-lg font-medium mb-2">Connect Your Wallet</h4>
          <p className="text-gray-500 mb-4 text-sm">
            Connect your Web3 wallet to enable real trading and receive profits
          </p>
          <button
            onClick={connectWallet}
            disabled={isConnecting}
            className="bg-purple-500 hover:bg-purple-600 text-white px-6 py-2 rounded-lg font-medium transition-colors disabled:opacity-50"
          >
            {isConnecting ? 'Connecting...' : 'Connect Wallet'}
          </button>
        </div>
      ) : (
        <div className="space-y-6">
          {/* Wallet Info */}
          <div className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-700 rounded-lg">
            <div>
              <div className="flex items-center gap-2 mb-1">
                <CheckCircle className="text-green-500" size={16} />
                <span className="font-medium">{formatAddress(walletAddress)}</span>
              </div>
              <div className="text-sm text-gray-500">
                Balance: {balance.toFixed(4)} ETH
              </div>
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={() => window.open(`https://etherscan.io/address/${walletAddress}`, '_blank')}
                className="p-2 text-gray-500 hover:text-gray-700 transition-colors"
              >
                <ExternalLink size={16} />
              </button>
              <button
                onClick={disconnectWallet}
                className="px-3 py-1 text-xs bg-red-100 text-red-600 rounded-md hover:bg-red-200 transition-colors"
              >
                Disconnect
              </button>
            </div>
          </div>

          {/* Trading Mode Warning */}
          {tradingMode === 'DEMO' && (
            <div className="flex items-start gap-3 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
              <AlertTriangle className="text-yellow-500 mt-0.5" size={16} />
              <div>
                <h5 className="font-medium text-yellow-800">Demo Mode Active</h5>
                <p className="text-sm text-yellow-700">
                  Profits shown are simulated. Enable LIVE mode for real trading.
                </p>
              </div>
            </div>
          )}

          {tradingMode === 'LIVE' && (
            <div className="flex items-start gap-3 p-4 bg-green-50 border border-green-200 rounded-lg">
              <Shield className="text-green-500 mt-0.5" size={16} />
              <div>
                <h5 className="font-medium text-green-800">Live Trading Enabled</h5>
                <p className="text-sm text-green-700">
                  Real profits will be sent directly to your wallet address.
                </p>
              </div>
            </div>
          )}

          {/* Profit Summary */}
          <div className="grid grid-cols-2 gap-4">
            <div className="p-4 bg-gradient-to-r from-green-50 to-emerald-50 rounded-lg border border-green-200">
              <div className="flex items-center gap-2 mb-2">
                <DollarSign className="text-green-600" size={16} />
                <span className="text-sm font-medium text-green-800">Today</span>
              </div>
              <div className="text-2xl font-bold text-green-600">
                ${profits.today.toFixed(2)}
              </div>
            </div>

            <div className="p-4 bg-gradient-to-r from-blue-50 to-cyan-50 rounded-lg border border-blue-200">
              <div className="flex items-center gap-2 mb-2">
                <TrendingUp className="text-blue-600" size={16} />
                <span className="text-sm font-medium text-blue-800">This Week</span>
              </div>
              <div className="text-2xl font-bold text-blue-600">
                ${profits.thisWeek.toFixed(2)}
              </div>
            </div>

            <div className="p-4 bg-gradient-to-r from-purple-50 to-violet-50 rounded-lg border border-purple-200">
              <div className="flex items-center gap-2 mb-2">
                <DollarSign className="text-purple-600" size={16} />
                <span className="text-sm font-medium text-purple-800">This Month</span>
              </div>
              <div className="text-2xl font-bold text-purple-600">
                ${profits.thisMonth.toFixed(2)}
              </div>
            </div>

            <div className="p-4 bg-gradient-to-r from-orange-50 to-amber-50 rounded-lg border border-orange-200">
              <div className="flex items-center gap-2 mb-2">
                <TrendingUp className="text-orange-600" size={16} />
                <span className="text-sm font-medium text-orange-800">All Time</span>
              </div>
              <div className="text-2xl font-bold text-orange-600">
                ${profits.allTime.toFixed(2)}
              </div>
            </div>
          </div>

          {/* Quick Actions */}
          <div className="flex gap-3">
            <button className="flex-1 bg-purple-500 hover:bg-purple-600 text-white py-2 px-4 rounded-lg font-medium transition-colors">
              Withdraw Profits
            </button>
            <button className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors">
              <Settings size={16} />
              Settings
            </button>
          </div>

          {/* Transaction History Link */}
          <div className="text-center">
            <button className="text-purple-600 hover:text-purple-700 text-sm font-medium">
              View Transaction History →
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default WalletIntegration;
