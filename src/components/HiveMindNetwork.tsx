import React, { useEffect, useState } from 'react';

interface Connection {
  from: number;
  to: number;
  strength: number;
  type: string;
  active: boolean;
  data: string;
}

interface Node {
  id: number;
  name: string;
  x: number;
  y: number;
  status: string;
}

const HiveMindNetwork: React.FC = () => {
  const [nodes] = useState<Node[]>([
    { id: 0, name: 'Alpha', x: 150, y: 150, status: 'active' },
    { id: 1, name: 'Beta', x: 450, y: 150, status: 'active' },
    { id: 2, name: 'Gamma', x: 300, y: 50, status: 'active' },
    { id: 3, name: 'Delta', x: 300, y: 250, status: 'idle' },
  ]);

  const [connections] = useState<Connection[]>([
    { from: 0, to: 1, strength: 0.8, type: 'telepathic', active: true, data: 'consciousness-stream' },
    { from: 1, to: 2, strength: 0.6, type: 'emotional', active: true, data: 'emotion-sync' },
    { from: 2, to: 3, strength: 0.7, type: 'cognitive', active: false, data: 'thought-transfer' },
    { from: 3, to: 0, strength: 0.9, type: 'intuitive', active: true, data: 'intuition-share' },
  ]);

  const [pulseAnimation, setPulseAnimation] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setPulseAnimation((prev) => (prev + 1) % 360);
    }, 50);
    return () => clearInterval(interval);
  }, []);

  const getConnectionPath = (conn: Connection) => {
    const fromNode = nodes[conn.from];
    const toNode = nodes[conn.to];
    return `M ${fromNode.x} ${fromNode.y} L ${toNode.x} ${toNode.y}`;
  };

  return (
    <div className="hive-mind-network" style={styles.container}>
      <div style={styles.header}>
        <h2 style={styles.title}>Hive Mind Network</h2>
        <p style={styles.subtitle}>Active Consciousness Connections</p>
      </div>
      
      <svg width="600" height="300" style={styles.svg}>
        {/* Draw connections */}
        {connections.map((conn, index) => (
          <g key={index}>
            <path
              d={getConnectionPath(conn)}
              stroke={conn.active ? '#00ffff' : '#444444'}
              strokeWidth={2 * conn.strength}
              fill="none"
              opacity={conn.strength}
              strokeDasharray={conn.active ? '5,5' : 'none'}
            >
              {conn.active && (
                <animate
                  attributeName="stroke-dashoffset"
                  values="10;0"
                  dur="1s"
                  repeatCount="indefinite"
                />
              )}
            </path>
          </g>
        ))}
        
        {/* Draw nodes */}
        {nodes.map((node) => (
          <g key={node.id}>
            <circle
              cx={node.x}
              cy={node.y}
              r={20 + Math.sin(pulseAnimation * Math.PI / 180 + node.id) * 3}
              fill={node.status === 'active' ? '#00ff88' : '#888888'}
              stroke="#ffffff"
              strokeWidth="2"
            />
            <text
              x={node.x}
              y={node.y + 5}
              textAnchor="middle"
              fill="white"
              fontSize="12"
              fontWeight="bold"
            >
              {node.name}
            </text>
          </g>
        ))}
      </svg>
      
      <div style={styles.stats}>
        <div style={styles.statItem}>Entities: {nodes.length}</div>
        <div style={styles.statItem}>Active Links: {connections.filter(c => c.active).length}</div>
        <div style={styles.statItem}>Sync Rate: 85%</div>
      </div>
    </div>
  );
};

const styles: { [key: string]: React.CSSProperties } = {
  container: {
    position: 'relative',
    width: '100%',
    minHeight: '500px',
    backgroundColor: '#0a0a0a',
    color: 'white',
    padding: '20px',
    fontFamily: 'Arial, sans-serif',
  },
  header: {
    marginBottom: '20px',
  },
  title: {
    fontSize: '24px',
    marginBottom: '10px',
  },
  subtitle: {
    fontSize: '14px',
    color: '#888',
  },
  svg: {
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    border: '1px solid #333',
    borderRadius: '10px',
    marginBottom: '20px',
  },
  stats: {
    display: 'flex',
    gap: '20px',
    backgroundColor: 'rgba(0, 0, 0, 0.7)',
    padding: '15px',
    borderRadius: '10px',
  },
  statItem: {
    fontSize: '14px',
  },
};

export default HiveMindNetwork;
