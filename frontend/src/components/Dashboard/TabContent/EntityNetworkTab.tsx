import React, { useState, useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { Network, Activity, Cpu, GitBranch, Zap } from 'lucide-react';
import { AnimatedCard } from '../../shared/AnimatedCard';

interface EntityNetworkTabProps {
  networkData?: any;
}

interface NetworkNode {
  id: string;
  name: string;
  x: number;
  y: number;
  color: string;
  activity: number;
  connections: string[];
}

interface NetworkEdge {
  from: string;
  to: string;
  strength: number;
  active: boolean;
  type: 'data' | 'consensus' | 'emotion';
}

export const EntityNetworkTab: React.FC<EntityNetworkTabProps> = () => {
  const svgRef = useRef<SVGSVGElement>(null);
  const [nodes] = useState<NetworkNode[]>([
    {
      id: 'alpha',
      name: 'Alpha',
      x: 200,
      y: 150,
      color: '#06b6d4',
      activity: 0.87,
      connections: ['beta', 'gamma', 'hive']
    },
    {
      id: 'beta',
      name: 'Beta',
      x: 400,
      y: 100,
      color: '#10b981',
      activity: 0.92,
      connections: ['alpha', 'gamma', 'hive']
    },
    {
      id: 'gamma',
      name: 'Gamma',
      x: 350,
      y: 250,
      color: '#8b5cf6',
      activity: 0.79,
      connections: ['alpha', 'beta', 'hive']
    },
    {
      id: 'hive',
      name: 'Hive Mind',
      x: 300,
      y: 175,
      color: '#f59e0b',
      activity: 0.95,
      connections: ['alpha', 'beta', 'gamma']
    }
  ]);

  const [edges, setEdges] = useState<NetworkEdge[]>([]);
  const [selectedNode, setSelectedNode] = useState<string | null>(null);
  const [messageFlow, setMessageFlow] = useState<any[]>([]);

  // Generate edges based on node connections
  useEffect(() => {
    const newEdges: NetworkEdge[] = [];
    nodes.forEach(node => {
      node.connections.forEach(targetId => {
        if (!newEdges.find(e => (e.from === node.id && e.to === targetId) || (e.from === targetId && e.to === node.id))) {
          newEdges.push({
            from: node.id,
            to: targetId,
            strength: Math.random() * 0.5 + 0.5,
            active: Math.random() > 0.3,
            type: ['data', 'consensus', 'emotion'][Math.floor(Math.random() * 3)] as 'data' | 'consensus' | 'emotion'
          });
        }
      });
    });
    setEdges(newEdges);
  }, [nodes]);

  // Simulate message flow
  useEffect(() => {
    const interval = setInterval(() => {
      const activeEdges = edges.filter(e => e.active);
      if (activeEdges.length > 0) {
        const randomEdge = activeEdges[Math.floor(Math.random() * activeEdges.length)];
        const fromNode = nodes.find(n => n.id === randomEdge.from);
        const toNode = nodes.find(n => n.id === randomEdge.to);
        
        if (fromNode && toNode) {
          const newMessage = {
            id: Date.now(),
            from: fromNode,
            to: toNode,
            progress: 0
          };
          setMessageFlow(prev => [...prev, newMessage]);
        }
      }
    }, 2000);

    return () => clearInterval(interval);
  }, [edges, nodes]);

  // Update message flow animation
  useEffect(() => {
    const interval = setInterval(() => {
      setMessageFlow(prev => {
        return prev.map(msg => ({
          ...msg,
          progress: msg.progress + 0.02
        })).filter(msg => msg.progress <= 1);
      });
    }, 50);

    return () => clearInterval(interval);
  }, []);

  const getEdgeColor = (type: string) => {
    switch (type) {
      case 'data': return '#06b6d4';
      case 'consensus': return '#10b981';
      case 'emotion': return '#8b5cf6';
      default: return '#6b7280';
    }
  };

  return (
    <div className="grid lg:grid-cols-3 gap-6">
      {/* Network Visualization */}
      <div className="lg:col-span-2">
        <AnimatedCard className="p-6" delay={0}>
          <h3 className="text-xl font-semibold text-white mb-6 flex items-center">
            <Network className="w-5 h-5 mr-2 text-cyan-400" />
            Entity Network Topology
          </h3>
          
          <div className="relative h-96 bg-gradient-to-br from-slate-900/50 to-purple-900/50 rounded-xl overflow-hidden">
            <svg ref={svgRef} className="w-full h-full">
              {/* Grid pattern */}
              <defs>
                <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
                  <path d="M 40 0 L 0 0 0 40" fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth="1"/>
                </pattern>
              </defs>
              <rect width="100%" height="100%" fill="url(#grid)" />
              
              {/* Edges */}
              {edges.map((edge, index) => {
                const fromNode = nodes.find(n => n.id === edge.from);
                const toNode = nodes.find(n => n.id === edge.to);
                if (!fromNode || !toNode) return null;
                
                return (
                  <g key={index}>
                    <line
                      x1={fromNode.x}
                      y1={fromNode.y}
                      x2={toNode.x}
                      y2={toNode.y}
                      stroke={getEdgeColor(edge.type)}
                      strokeWidth={edge.strength * 3}
                      strokeOpacity={edge.active ? 0.6 : 0.2}
                      className="transition-all duration-300"
                    />
                  </g>
                );
              })}
              
              {/* Message Flow Animation */}
              {messageFlow.map(msg => {
                const x = msg.from.x + (msg.to.x - msg.from.x) * msg.progress;
                const y = msg.from.y + (msg.to.y - msg.from.y) * msg.progress;
                
                return (
                  <circle
                    key={msg.id}
                    cx={x}
                    cy={y}
                    r="4"
                    fill="#f59e0b"
                    className="animate-pulse"
                  >
                    <animate
                      attributeName="r"
                      values="4;8;4"
                      dur="1s"
                      repeatCount="indefinite"
                    />
                  </circle>
                );
              })}
              
              {/* Nodes */}
              {nodes.map(node => (
                <g key={node.id}>
                  {/* Node glow effect */}
                  <circle
                    cx={node.x}
                    cy={node.y}
                    r="35"
                    fill={node.color}
                    fillOpacity="0.1"
                    className="animate-pulse"
                  />
                  
                  {/* Node circle */}
                  <circle
                    cx={node.x}
                    cy={node.y}
                    r="25"
                    fill="rgba(0, 0, 0, 0.8)"
                    stroke={node.color}
                    strokeWidth="2"
                    className="cursor-pointer hover:fill-opacity-60 transition-all"
                    onClick={() => setSelectedNode(node.id)}
                  />
                  
                  {/* Node icon */}
                  <text
                    x={node.x}
                    y={node.y + 5}
                    textAnchor="middle"
                    className="text-lg fill-white pointer-events-none"
                  >
                    {node.id === 'alpha' ? '🤖' : node.id === 'beta' ? '🧠' : node.id === 'gamma' ? '💜' : '🌐'}
                  </text>
                  
                  {/* Node label */}
                  <text
                    x={node.x}
                    y={node.y + 45}
                    textAnchor="middle"
                    className="text-xs fill-white font-medium"
                  >
                    {node.name}
                  </text>
                  
                  {/* Activity indicator */}
                  <circle
                    cx={node.x + 20}
                    cy={node.y - 20}
                    r="5"
                    fill={node.activity > 0.8 ? '#10b981' : '#f59e0b'}
                    className="animate-pulse"
                  />
                </g>
              ))}
            </svg>
          </div>
          
          {/* Legend */}
          <div className="flex items-center justify-center space-x-6 mt-4">
            <div className="flex items-center space-x-2">
              <div className="w-3 h-1 bg-cyan-400" />
              <span className="text-xs text-white/70">Data Flow</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-3 h-1 bg-green-400" />
              <span className="text-xs text-white/70">Consensus</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-3 h-1 bg-purple-400" />
              <span className="text-xs text-white/70">Emotion</span>
            </div>
          </div>
        </AnimatedCard>
      </div>
      
      {/* Network Statistics */}
      <div className="space-y-4">
        {/* Entity Performance */}
        <AnimatedCard className="p-4" delay={0.1}>
          <h4 className="font-semibold text-white mb-4 flex items-center">
            <Activity className="w-4 h-4 mr-2 text-cyan-400" />
            Entity Performance
          </h4>
          <div className="space-y-3">
            {nodes.filter(n => n.id !== 'hive').map(node => (
              <div key={node.id} className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-white/80 font-medium">{node.name}</span>
                  <span className="text-sm" style={{ color: node.color }}>
                    {(node.activity * 100).toFixed(0)}%
                  </span>
                </div>
                <div className="w-full bg-white/10 rounded-full h-2">
                  <div
                    className="h-2 rounded-full transition-all duration-500"
                    style={{
                      width: `${node.activity * 100}%`,
                      backgroundColor: node.color
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </AnimatedCard>
        
        {/* Communication Stats */}
        <AnimatedCard className="p-4" delay={0.2}>
          <h4 className="font-semibold text-white mb-4 flex items-center">
            <GitBranch className="w-4 h-4 mr-2 text-purple-400" />
            Communication Stats
          </h4>
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-white/70 text-sm">Messages/min</span>
              <span className="text-cyan-400 font-medium">247</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-white/70 text-sm">Consensus Rate</span>
              <span className="text-green-400 font-medium">89%</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-white/70 text-sm">Sync Latency</span>
              <span className="text-yellow-400 font-medium">12ms</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-white/70 text-sm">Network Health</span>
              <span className="text-green-400 font-medium">Optimal</span>
            </div>
          </div>
        </AnimatedCard>
        
        {/* Selected Node Details */}
        {selectedNode && (
          <AnimatedCard className="p-4" delay={0.3}>
            <h4 className="font-semibold text-white mb-4 flex items-center">
              <Cpu className="w-4 h-4 mr-2 text-yellow-400" />
              {nodes.find(n => n.id === selectedNode)?.name} Details
            </h4>
            <div className="space-y-3 text-sm">
              <div>
                <span className="text-white/70">Specialization:</span>
                <p className="text-white/90">
                  {selectedNode === 'alpha' ? 'Risk Analysis & Data Processing' :
                   selectedNode === 'beta' ? 'Pattern Recognition & Strategy' :
                   selectedNode === 'gamma' ? 'Market Sentiment & Intuition' :
                   'Collective Intelligence Coordination'}
                </p>
              </div>
              <div>
                <span className="text-white/70">Current Task:</span>
                <p className="text-white/90">
                  {selectedNode === 'alpha' ? 'Analyzing cross-chain liquidity' :
                   selectedNode === 'beta' ? 'Identifying arbitrage patterns' :
                   selectedNode === 'gamma' ? 'Monitoring trader sentiment' :
                   'Synthesizing entity insights'}
                </p>
              </div>
              <div>
                <span className="text-white/70">Success Rate:</span>
                <p className="text-green-400 font-medium">
                  {selectedNode === 'alpha' ? '94.2%' :
                   selectedNode === 'beta' ? '87.5%' :
                   selectedNode === 'gamma' ? '91.8%' :
                   '96.7%'}
                </p>
              </div>
            </div>
          </AnimatedCard>
        )}
      </div>
    </div>
  );
};
