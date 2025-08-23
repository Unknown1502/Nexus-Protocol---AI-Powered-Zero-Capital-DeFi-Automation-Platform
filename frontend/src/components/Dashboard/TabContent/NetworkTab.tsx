import React, { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { Network, Globe, Zap, Activity } from 'lucide-react';
import { AnimatedCard } from '../../shared/AnimatedCard';

interface NetworkTabProps {
  // Props can be added here when needed
}

export const NetworkTab: React.FC<NetworkTabProps> = () => {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  // Active nodes by blockchain
  const blockchainNodes = [
    { chain: 'Andromeda', nodes: 12, color: '#06b6d4' },
    { chain: 'Cosmos Hub', nodes: 8, color: '#8b5cf6' },
    { chain: 'Osmosis', nodes: 10, color: '#f59e0b' },
    { chain: 'Juno', nodes: 6, color: '#10b981' },
    { chain: 'Stargaze', nodes: 4, color: '#ef4444' },
  ];

  // IBC Connection status
  const connections = [
    { from: 'Andromeda', to: 'Cosmos Hub', status: 'active', syncRate: 98.5, latency: 120 },
    { from: 'Andromeda', to: 'Osmosis', status: 'active', syncRate: 97.2, latency: 145 },
    { from: 'Cosmos Hub', to: 'Osmosis', status: 'active', syncRate: 99.1, latency: 110 },
    { from: 'Andromeda', to: 'Juno', status: 'syncing', syncRate: 85.3, latency: 180 },
    { from: 'Osmosis', to: 'Stargaze', status: 'active', syncRate: 96.8, latency: 135 },
  ];

  // Network topology visualization
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const width = canvas.width;
    const height = canvas.height;

    // Clear canvas
    ctx.clearRect(0, 0, width, height);

    // Draw network nodes
    const nodes = [
      { x: width / 2, y: height / 2, label: 'Andromeda', color: '#06b6d4' },
      { x: width / 4, y: height / 3, label: 'Cosmos', color: '#8b5cf6' },
      { x: 3 * width / 4, y: height / 3, label: 'Osmosis', color: '#f59e0b' },
      { x: width / 4, y: 2 * height / 3, label: 'Juno', color: '#10b981' },
      { x: 3 * width / 4, y: 2 * height / 3, label: 'Stargaze', color: '#ef4444' },
    ];

    // Draw connections
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.1)';
    ctx.lineWidth = 2;
    nodes.forEach((node, i) => {
      nodes.forEach((targetNode, j) => {
        if (i < j) {
          ctx.beginPath();
          ctx.moveTo(node.x, node.y);
          ctx.lineTo(targetNode.x, targetNode.y);
          ctx.stroke();
        }
      });
    });

    // Draw nodes
    nodes.forEach((node) => {
      // Glow effect
      const gradient = ctx.createRadialGradient(node.x, node.y, 0, node.x, node.y, 30);
      gradient.addColorStop(0, node.color + '40');
      gradient.addColorStop(1, 'transparent');
      ctx.fillStyle = gradient;
      ctx.beginPath();
      ctx.arc(node.x, node.y, 30, 0, Math.PI * 2);
      ctx.fill();

      // Node circle
      ctx.fillStyle = node.color;
      ctx.beginPath();
      ctx.arc(node.x, node.y, 15, 0, Math.PI * 2);
      ctx.fill();

      // Label
      ctx.fillStyle = '#ffffff';
      ctx.font = '12px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(node.label, node.x, node.y + 35);
    });

    // Animate particles
    let particles: any[] = [];
    const animateParticles = () => {
      ctx.clearRect(0, 0, width, height);
      
      // Redraw static elements
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.1)';
      ctx.lineWidth = 2;
      nodes.forEach((node, i) => {
        nodes.forEach((targetNode, j) => {
          if (i < j) {
            ctx.beginPath();
            ctx.moveTo(node.x, node.y);
            ctx.lineTo(targetNode.x, targetNode.y);
            ctx.stroke();
          }
        });
      });

      nodes.forEach((node) => {
        const gradient = ctx.createRadialGradient(node.x, node.y, 0, node.x, node.y, 30);
        gradient.addColorStop(0, node.color + '40');
        gradient.addColorStop(1, 'transparent');
        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.arc(node.x, node.y, 30, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = node.color;
        ctx.beginPath();
        ctx.arc(node.x, node.y, 15, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#ffffff';
        ctx.font = '12px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(node.label, node.x, node.y + 35);
      });

      // Add new particles
      if (Math.random() < 0.1) {
        const sourceNode = nodes[Math.floor(Math.random() * nodes.length)];
        const targetNode = nodes[Math.floor(Math.random() * nodes.length)];
        if (sourceNode !== targetNode) {
          particles.push({
            x: sourceNode.x,
            y: sourceNode.y,
            targetX: targetNode.x,
            targetY: targetNode.y,
            progress: 0,
            color: sourceNode.color
          });
        }
      }

      // Update and draw particles
      particles = particles.filter(particle => {
        particle.progress += 0.02;
        const x = particle.x + (particle.targetX - particle.x) * particle.progress;
        const y = particle.y + (particle.targetY - particle.y) * particle.progress;

        ctx.fillStyle = particle.color;
        ctx.beginPath();
        ctx.arc(x, y, 3, 0, Math.PI * 2);
        ctx.fill();

        return particle.progress < 1;
      });

      requestAnimationFrame(animateParticles);
    };

    animateParticles();
  }, []);

  return (
    <div className="space-y-6">
      <div className="grid lg:grid-cols-2 gap-6">
        {/* Active Nodes by Blockchain */}
        <AnimatedCard className="p-6" delay={0}>
          <h3 className="text-xl font-semibold text-white mb-6 flex items-center">
            <Globe className="w-5 h-5 mr-2 text-cyan-400" />
            Active Nodes by Blockchain
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={blockchainNodes} layout="horizontal">
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis dataKey="chain" stroke="#9CA3AF" />
                <YAxis stroke="#9CA3AF" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: 'rgba(0, 0, 0, 0.8)', 
                    border: '1px solid rgba(255, 255, 255, 0.1)',
                    borderRadius: '8px'
                  }}
                />
                <Bar dataKey="nodes" radius={[0, 8, 8, 0]}>
                  {blockchainNodes.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </AnimatedCard>

        {/* Network Topology Visualization */}
        <AnimatedCard className="p-6" delay={0.1}>
          <h3 className="text-xl font-semibold text-white mb-6 flex items-center">
            <Network className="w-5 h-5 mr-2 text-purple-400" />
            Network Topology
          </h3>
          <div className="relative h-64 bg-black/40 rounded-lg overflow-hidden">
            <canvas 
              ref={canvasRef} 
              width={400} 
              height={256}
              className="w-full h-full"
            />
          </div>
        </AnimatedCard>
      </div>

      {/* IBC Connection Status Table */}
      <AnimatedCard className="p-6" delay={0.2}>
        <h3 className="text-xl font-semibold text-white mb-6 flex items-center">
          <Zap className="w-5 h-5 mr-2 text-yellow-400" />
          IBC Connection Status
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-white/10">
                <th className="text-left py-3 px-4 text-white/70 font-medium">Connection</th>
                <th className="text-left py-3 px-4 text-white/70 font-medium">Status</th>
                <th className="text-left py-3 px-4 text-white/70 font-medium">Sync Rate</th>
                <th className="text-left py-3 px-4 text-white/70 font-medium">Latency</th>
              </tr>
            </thead>
            <tbody>
              {connections.map((conn, index) => (
                <motion.tr
                  key={index}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.3 + index * 0.1 }}
                  className="border-b border-white/5 hover:bg-white/5 transition-colors"
                >
                  <td className="py-3 px-4">
                    <div className="flex items-center space-x-2">
                      <span className="text-white">{conn.from}</span>
                      <span className="text-white/50">→</span>
                      <span className="text-white">{conn.to}</span>
                    </div>
                  </td>
                  <td className="py-3 px-4">
                    <div className="flex items-center space-x-2">
                      <div className={`w-2 h-2 rounded-full ${
                        conn.status === 'active' ? 'bg-green-400' : 'bg-yellow-400'
                      } animate-pulse`} />
                      <span className={`text-sm ${
                        conn.status === 'active' ? 'text-green-400' : 'text-yellow-400'
                      }`}>
                        {conn.status.toUpperCase()}
                      </span>
                    </div>
                  </td>
                  <td className="py-3 px-4">
                    <div className="flex items-center space-x-2">
                      <div className="w-24 h-2 bg-gray-700 rounded-full overflow-hidden">
                        <motion.div
                          className={`h-full ${
                            conn.syncRate > 95 ? 'bg-green-400' :
                            conn.syncRate > 85 ? 'bg-yellow-400' :
                            'bg-red-400'
                          }`}
                          initial={{ width: 0 }}
                          animate={{ width: `${conn.syncRate}%` }}
                          transition={{ duration: 1, delay: 0.5 + index * 0.1 }}
                        />
                      </div>
                      <span className="text-white/70 text-sm">{conn.syncRate}%</span>
                    </div>
                  </td>
                  <td className="py-3 px-4">
                    <span className={`text-sm ${
                      conn.latency < 150 ? 'text-green-400' :
                      conn.latency < 200 ? 'text-yellow-400' :
                      'text-red-400'
                    }`}>
                      {conn.latency}ms
                    </span>
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>
      </AnimatedCard>

      {/* Network Statistics */}
      <div className="grid md:grid-cols-3 gap-6">
        <AnimatedCard className="p-6" delay={0.4}>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-white/70 text-sm">Total Nodes</p>
              <p className="text-2xl font-bold text-cyan-400">40</p>
            </div>
            <Activity className="w-8 h-8 text-cyan-400/20" />
          </div>
        </AnimatedCard>
        
        <AnimatedCard className="p-6" delay={0.5}>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-white/70 text-sm">Active Connections</p>
              <p className="text-2xl font-bold text-purple-400">12</p>
            </div>
            <Network className="w-8 h-8 text-purple-400/20" />
          </div>
        </AnimatedCard>
        
        <AnimatedCard className="p-6" delay={0.6}>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-white/70 text-sm">Avg Latency</p>
              <p className="text-2xl font-bold text-green-400">138ms</p>
            </div>
            <Zap className="w-8 h-8 text-green-400/20" />
          </div>
        </AnimatedCard>
      </div>
    </div>
  );
};
