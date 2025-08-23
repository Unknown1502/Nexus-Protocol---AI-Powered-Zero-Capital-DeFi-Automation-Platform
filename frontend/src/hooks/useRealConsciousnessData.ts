"""
React Hook for Real Consciousness Data
"""

import { useState, useEffect, useCallback, useRef } from 'react';
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
const WS_URL = process.env.REACT_APP_WS_URL || 'ws://localhost:8000/ws';

// Types
export interface MarketData {
  symbol: string;
  price: number;
  volume_24h: number;
  price_change_24h: number;
  high_24h: number;
  low_24h: number;
  volatility: number;
  rsi: number;
  timestamp: string;
}

export interface SentimentData {
  symbol: string;
  overall_sentiment: number;
  sentiment_label: string;
  fear_greed_index: number;
  confidence: number;
  emotions: Record<string, number>;
}

export interface Pattern {
  pattern_type: string;
  confidence: number;
  timeframe: string;
  price_target?: number;
  stop_loss?: number;
  description: string;
}

export interface ConsciousnessState {
  entity_id: string;
  awareness_level: number;
  confidence: number;
  emotional_state: Record<string, number>;
  focus: string;
  intuition_strength: number;
  personality_traits: Record<string, number>;
}

export interface TradingDecision {
  entity_id: string;
  action: string;
  symbol: string;
  confidence: number;
  quantity: number;
  reasoning: string[];
}

export interface PerformanceMetrics {
  total_balance: number;
  total_pnl: number;
  win_rate: number;
  sharpe_ratio: number;
  max_drawdown: number;
  total_trades: number;
  open_positions: number;
  successful_trades: number;
}

export interface Position {
  symbol: string;
  side: string;
  quantity: number;
  entry_price: number;
  current_price: number;
  unrealized_pnl: number;
  realized_pnl: number;
}

export interface Memory {
  content: string;
  importance: number;
  emotional_weight: number;
  timestamp: string;
}

// WebSocket message types
interface WSMessage {
  type: string;
  timestamp: string;
  data?: any;
  [key: string]: any;
}

// Main hook
export const useRealConsciousnessData = () => {
  // State
  const [isConnected, setIsConnected] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  // Market data
  const [marketData, setMarketData] = useState<Record<string, MarketData>>({});
  const [sentimentData, setSentimentData] = useState<Record<string, SentimentData>>({});
  const [patterns, setPatterns] = useState<Record<string, Pattern[]>>({});
  
  // Consciousness data
  const [consciousnessStates, setConsciousnessStates] = useState<ConsciousnessState[]>([]);
  const [tradingDecisions, setTradingDecisions] = useState<TradingDecision[]>([]);
  const [collectiveDecision, setCollectiveDecision] = useState<any>(null);
  
  // Performance data
  const [performanceMetrics, setPerformanceMetrics] = useState<PerformanceMetrics | null>(null);
  const [positions, setPositions] = useState<Position[]>([]);
  const [memories, setMemories] = useState<Record<string, Memory[]>>({});
  
  // WebSocket ref
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const reconnectAttempts = useRef(0);
  
  // API calls
  const fetchMarketData = useCallback(async (symbol: string) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/market/${symbol}`);
      setMarketData(prev => ({ ...prev, [symbol]: response.data }));
      return response.data;
    } catch (err) {
      console.error('Error fetching market data:', err);
      throw err;
    }
  }, []);
  
  const fetchSentiment = useCallback(async (symbol: string) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/sentiment/${symbol}`);
      setSentimentData(prev => ({ ...prev, [symbol]: response.data }));
      return response.data;
    } catch (err) {
      console.error('Error fetching sentiment:', err);
      throw err;
    }
  }, []);
  
  const fetchPatterns = useCallback(async (symbol: string) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/patterns/${symbol}`);
      setPatterns(prev => ({ ...prev, [symbol]: response.data }));
      return response.data;
    } catch (err) {
      console.error('Error fetching patterns:', err);
      throw err;
    }
  }, []);
  
  const fetchConsciousnessStates = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/consciousness`);
      setConsciousnessStates(response.data);
      return response.data;
    } catch (err) {
      console.error('Error fetching consciousness states:', err);
      throw err;
    }
  }, []);
  
  const fetchTradingDecisions = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/trading/decisions`);
      setTradingDecisions(response.data);
      return response.data;
    } catch (err) {
      console.error('Error fetching trading decisions:', err);
      throw err;
    }
  }, []);
  
  const fetchPerformanceMetrics = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/performance`);
      setPerformanceMetrics(response.data);
      return response.data;
    } catch (err) {
      console.error('Error fetching performance metrics:', err);
      throw err;
    }
  }, []);
  
  const fetchPositions = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/positions`);
      setPositions(response.data.positions || []);
      return response.data;
    } catch (err) {
      console.error('Error fetching positions:', err);
      throw err;
    }
  }, []);
  
  const fetchMemories = useCallback(async (entityId: string) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/memory/${entityId}`);
      setMemories(prev => ({ ...prev, [entityId]: response.data.memories }));
      return response.data;
    } catch (err) {
      console.error('Error fetching memories:', err);
      throw err;
    }
  }, []);
  
  const fetchCollectiveDecision = useCallback(async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/collective/decision`);
      setCollectiveDecision(response.data);
      return response.data;
    } catch (err) {
      console.error('Error fetching collective decision:', err);
      throw err;
    }
  }, []);
  
  // Trading actions
  const executeTrade = useCallback(async (
    symbol: string,
    action: string,
    quantity: number,
    orderType: string = 'market',
    price?: number
  ) => {
    try {
      const response = await axios.post(`${API_BASE_URL}/trading/execute`, {
        symbol,
        action,
        quantity,
        order_type: orderType,
        price
      });
      
      // Refresh positions and performance
      await fetchPositions();
      await fetchPerformanceMetrics();
      
      return response.data;
    } catch (err) {
      console.error('Error executing trade:', err);
      throw err;
    }
  }, [fetchPositions, fetchPerformanceMetrics]);
  
  // WebSocket connection
  const connectWebSocket = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }
    
    try {
      const ws = new WebSocket(WS_URL);
      
      ws.onopen = () => {
        console.log('WebSocket connected');
        setIsConnected(true);
        reconnectAttempts.current = 0;
        
        // Subscribe to updates
        ws.send(JSON.stringify({
          type: 'subscribe',
          symbols: ['bitcoin', 'ethereum', 'binancecoin'],
          entities: ['nexus_alpha', 'nexus_beta', 'nexus_gamma']
        }));
      };
      
      ws.onmessage = (event) => {
        try {
          const message: WSMessage = JSON.parse(event.data);
          handleWebSocketMessage(message);
        } catch (err) {
          console.error('Error parsing WebSocket message:', err);
        }
      };
      
      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        setError('WebSocket connection error');
      };
      
      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setIsConnected(false);
        wsRef.current = null;
        
        // Attempt reconnection
        if (reconnectAttempts.current < 5) {
          reconnectAttempts.current++;
          const delay = Math.min(1000 * Math.pow(2, reconnectAttempts.current), 30000);
          
          reconnectTimeoutRef.current = setTimeout(() => {
            console.log(`Attempting reconnection ${reconnectAttempts.current}/5...`);
            connectWebSocket();
          }, delay);
        }
      };
      
      wsRef.current = ws;
    } catch (err) {
      console.error('Error creating WebSocket:', err);
      setError('Failed to connect to WebSocket');
    }
  }, []);
  
  // Handle WebSocket messages
  const handleWebSocketMessage = (message: WSMessage) => {
    switch (message.type) {
      case 'market_update':
        setMarketData(prev => ({
          ...prev,
          [message.symbol]: message.data
        }));
        break;
        
      case 'consciousness_update':
        setConsciousnessStates(prev => {
          const index = prev.findIndex(s => s.entity_id === message.entity_id);
          if (index >= 0) {
            const updated = [...prev];
            updated[index] = { ...updated[index], ...message.state };
            return updated;
          }
          return prev;
        });
        break;
        
      case 'trade_event':
        setTradingDecisions(prev => [message.trade, ...prev].slice(0, 50));
        break;
        
      case 'pattern_detection':
        setPatterns(prev => ({
          ...prev,
          [message.symbol]: message.patterns
        }));
        break;
        
      case 'sentiment_update':
        setSentimentData(prev => ({
          ...prev,
          [message.symbol]: message.sentiment
        }));
        break;
        
      case 'collective_decision':
        setCollectiveDecision(message.decision);
        break;
        
      case 'performance_update':
        setPerformanceMetrics(message.metrics);
        break;
        
      case 'initial':
        // Handle initial data load
        if (message.market_data) {
          setMarketData(message.market_data);
        }
        if (message.consciousness_states) {
          setConsciousnessStates(Object.values(message.consciousness_states));
        }
        if (message.recent_trades) {
          setTradingDecisions(message.recent_trades);
        }
        break;
        
      case 'pong':
        // Keep-alive response
        break;
        
      default:
        console.log('Unknown message type:', message.type);
    }
  };
  
  // Send WebSocket message
  const sendWebSocketMessage = useCallback((message: any) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message));
    } else {
      console.warn('WebSocket not connected');
    }
  }, []);
  
  // Initial data load
  const loadInitialData = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      // Load all initial data in parallel
      const symbols = ['bitcoin', 'ethereum', 'binancecoin'];
      const entities = ['nexus_alpha', 'nexus_beta', 'nexus_gamma'];
      
      await Promise.all([
        // Market data
        ...symbols.map(symbol => fetchMarketData(symbol)),
        ...symbols.map(symbol => fetchSentiment(symbol)),
        ...symbols.map(symbol => fetchPatterns(symbol)),
        
        // Consciousness data
        fetchConsciousnessStates(),
        fetchTradingDecisions(),
        fetchCollectiveDecision(),
        
        // Performance data
        fetchPerformanceMetrics(),
        fetchPositions(),
        
        // Memories
        ...entities.map(entity => fetchMemories(entity))
      ]);
      
    } catch (err) {
      console.error('Error loading initial data:', err);
      setError('Failed to load initial data');
    } finally {
      setIsLoading(false);
    }
  }, [
    fetchMarketData,
    fetchSentiment,
    fetchPatterns,
    fetchConsciousnessStates,
    fetchTradingDecisions,
    fetchCollectiveDecision,
    fetchPerformanceMetrics,
    fetchPositions,
    fetchMemories
  ]);
  
  // Refresh data
  const refreshData = useCallback(async () => {
    await loadInitialData();
  }, [loadInitialData]);
  
  // Keep-alive ping
  useEffect(() => {
    const interval = setInterval(() => {
      sendWebSocketMessage({ type: 'ping' });
    }, 30000); // Every 30 seconds
    
    return () => clearInterval(interval);
  }, [sendWebSocketMessage]);
  
  // Initialize on mount
  useEffect(() => {
    loadInitialData();
    connectWebSocket();
    
    return () => {
      // Cleanup
      if (wsRef.current) {
        wsRef.current.close();
      }
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
    };
  }, []);
  
  return {
    // Connection status
    isConnected,
    isLoading,
    error,
    
    // Data
    marketData,
    sentimentData,
    patterns,
    consciousnessStates,
    tradingDecisions,
    collectiveDecision,
    performanceMetrics,
    positions,
    memories,
    
    // Actions
    executeTrade,
    refreshData,
    sendWebSocketMessage,
    
    // Individual fetch functions
    fetchMarketData,
    fetchSentiment,
    fetchPatterns,
    fetchConsciousnessStates,
    fetchTradingDecisions,
    fetchPerformanceMetrics,
    fetchPositions,
    fetchMemories,
    fetchCollectiveDecision
  };
};

export default useRealConsciousnessData;
