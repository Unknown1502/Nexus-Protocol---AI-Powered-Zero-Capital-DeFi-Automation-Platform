import { useState, useEffect, useRef } from 'react'
import axios from 'axios'

interface Entity {
  consciousness: {
    entity_id: string
    awareness_level: number
    confidence: number
    emotional_state: Record<string, number>
    focus: string
    mood: string
    intuition_strength: number
    personality_traits: Record<string, number>
  }
  portfolio: {
    entity_id: string
    portfolio_value: number
    positions: number
    total_unrealized_pnl: number
    total_trades: number
    performance_metrics: {
      total_return: number
      win_rate: number
      sharpe_ratio: number
      max_drawdown: number
    }
  }
}

interface SystemData {
  timestamp: string
  entities: Record<string, Entity>
  hivemind: {
    entities_count: number
    active_decisions: number
    total_decisions: number
    intelligence_metrics: {
      collective_iq: number
      consensus_strength: number
      decision_accuracy: number
      learning_velocity: number
      network_coherence: number
    }
  }
  andromeda: {
    ado_address: string
    chain_id: string
    registered_entities: number
    active_entities: number
  }
  pulsar: {
    capabilities: Record<string, boolean>
    endpoint: string
    status: string
    version: string
  }
  market_data: {
    symbol: string
    current_price: {
      usd: number
      btc: number
      eth: number
    }
    price_change_24h: number
    market_conditions: string
  }
}

interface Node3D {
  id: string
  x: number
  y: number
  z: number
  color: string
  size: number
  activity: number
  pulse: number
}

interface Connection3D {
  from: string
  to: string
  strength: number
  active: boolean
  dataFlow: number
}

// 3D Network Visualization Component
function Network3D({ entities, networkCoherence }: { entities: [string, Entity][], networkCoherence: number }) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const animationRef = useRef<number>()
  const rotationRef = useRef({ x: 0, y: 0 })
  const timeRef = useRef(0)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return

    const ctx = canvas.getContext('2d')
    if (!ctx) return

    // Set canvas size
    canvas.width = canvas.offsetWidth * window.devicePixelRatio
    canvas.height = canvas.offsetHeight * window.devicePixelRatio
    ctx.scale(window.devicePixelRatio, window.devicePixelRatio)

    const centerX = canvas.offsetWidth / 2
    const centerY = canvas.offsetHeight / 2

    // Create 3D nodes for entities
    const nodes: Node3D[] = entities.map(([entityId, entity], index) => {
      const angle = (index * 2 * Math.PI) / entities.length
      const radius = 100
      return {
        id: entityId,
        x: Math.cos(angle) * radius,
        y: Math.sin(angle) * radius,
        z: Math.sin(timeRef.current * 0.5 + index) * 20,
        color: entityId === 'nexus_alpha' ? '#ef4444' : 
               entityId === 'nexus_beta' ? '#3b82f6' : '#8b5cf6',
        size: 25 + entity.consciousness.awareness_level * 35,
        activity: entity.consciousness.confidence,
        pulse: Math.sin(timeRef.current * 2 + index) * 0.5 + 0.5
      }
    })

    // Create connections between nodes
    const connections: Connection3D[] = []
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        connections.push({
          from: nodes[i].id,
          to: nodes[j].id,
          strength: networkCoherence,
          active: Math.sin(timeRef.current + i + j) > 0,
          dataFlow: Math.sin(timeRef.current * 3 + i * j) * 0.5 + 0.5
        })
      }
    }

    const animate = () => {
      timeRef.current += 0.02
      ctx.clearRect(0, 0, canvas.offsetWidth, canvas.offsetHeight)
      
      // Create starfield background
      ctx.fillStyle = 'rgba(255, 255, 255, 0.1)'
      for (let i = 0; i < 50; i++) {
        const x = (Math.sin(timeRef.current * 0.1 + i) * 0.5 + 0.5) * canvas.offsetWidth
        const y = (Math.cos(timeRef.current * 0.15 + i) * 0.5 + 0.5) * canvas.offsetHeight
        ctx.beginPath()
        ctx.arc(x, y, 1, 0, 2 * Math.PI)
        ctx.fill()
      }
      
      // Update rotation
      rotationRef.current.y += 0.008
      rotationRef.current.x = Math.sin(timeRef.current * 0.3) * 0.2
      
      // Update node positions
      nodes.forEach((node, index) => {
        const angle = (index * 2 * Math.PI) / entities.length + timeRef.current * 0.1
        const radius = 100 + Math.sin(timeRef.current + index) * 20
        node.x = Math.cos(angle) * radius
        node.y = Math.sin(angle) * radius
        node.z = Math.sin(timeRef.current * 0.5 + index) * 30
        node.pulse = Math.sin(timeRef.current * 2 + index) * 0.5 + 0.5
      })

      // Sort nodes by z-depth for proper rendering
      const sortedNodes = [...nodes].sort((a, b) => {
        const aZ = a.z * Math.cos(rotationRef.current.x) - a.y * Math.sin(rotationRef.current.x)
        const bZ = b.z * Math.cos(rotationRef.current.x) - b.y * Math.sin(rotationRef.current.x)
        return aZ - bZ
      })
      
      // Draw connections
      connections.forEach(conn => {
        const fromNode = nodes.find(n => n.id === conn.from)
        const toNode = nodes.find(n => n.id === conn.to)
        
        if (fromNode && toNode) {
          // Apply 3D rotation
          const fromRotY = fromNode.x * Math.cos(rotationRef.current.y) - fromNode.z * Math.sin(rotationRef.current.y)
          const fromRotZ = fromNode.x * Math.sin(rotationRef.current.y) + fromNode.z * Math.cos(rotationRef.current.y)
          const fromRotX = fromNode.y * Math.cos(rotationRef.current.x) - fromRotZ * Math.sin(rotationRef.current.x)
          const fromFinalZ = fromNode.y * Math.sin(rotationRef.current.x) + fromRotZ * Math.cos(rotationRef.current.x)
          
          const toRotY = toNode.x * Math.cos(rotationRef.current.y) - toNode.z * Math.sin(rotationRef.current.y)
          const toRotZ = toNode.x * Math.sin(rotationRef.current.y) + toNode.z * Math.cos(rotationRef.current.y)
          const toRotX = toNode.y * Math.cos(rotationRef.current.x) - toRotZ * Math.sin(rotationRef.current.x)
          const toFinalZ = toNode.y * Math.sin(rotationRef.current.x) + toRotZ * Math.cos(rotationRef.current.x)
          
          // Project to 2D
          const perspective = 300
          const fromScreenX = centerX + (fromRotY * perspective) / (perspective + fromFinalZ)
          const fromScreenY = centerY + (fromRotX * perspective) / (perspective + fromFinalZ)
          const toScreenX = centerX + (toRotY * perspective) / (perspective + toFinalZ)
          const toScreenY = centerY + (toRotX * perspective) / (perspective + toFinalZ)
          
          // Draw connection line with data flow animation
          if (conn.active) {
            const gradient = ctx.createLinearGradient(fromScreenX, fromScreenY, toScreenX, toScreenY)
            gradient.addColorStop(0, `rgba(34, 197, 94, ${conn.strength * 0.8})`)
            gradient.addColorStop(conn.dataFlow, `rgba(34, 197, 94, ${conn.strength})`)
            gradient.addColorStop(1, `rgba(34, 197, 94, ${conn.strength * 0.3})`)
            
            ctx.beginPath()
            ctx.moveTo(fromScreenX, fromScreenY)
            ctx.lineTo(toScreenX, toScreenY)
            ctx.strokeStyle = gradient
            ctx.lineWidth = 2 + conn.strength * 4
            ctx.shadowColor = '#22c55e'
            ctx.shadowBlur = 15
            ctx.stroke()
            ctx.shadowBlur = 0
            
            // Data packet animation
            const packetX = fromScreenX + (toScreenX - fromScreenX) * conn.dataFlow
            const packetY = fromScreenY + (toScreenY - fromScreenY) * conn.dataFlow
            ctx.beginPath()
            ctx.arc(packetX, packetY, 3, 0, 2 * Math.PI)
            ctx.fillStyle = '#22c55e'
            ctx.shadowColor = '#22c55e'
            ctx.shadowBlur = 10
            ctx.fill()
            ctx.shadowBlur = 0
          } else {
            ctx.beginPath()
            ctx.moveTo(fromScreenX, fromScreenY)
            ctx.lineTo(toScreenX, toScreenY)
            ctx.strokeStyle = `rgba(75, 85, 99, 0.2)`
            ctx.lineWidth = 1
            ctx.stroke()
          }
        }
      })
      
      // Draw nodes
      sortedNodes.forEach(node => {
        // Apply 3D rotation
        const rotatedY = node.x * Math.cos(rotationRef.current.y) - node.z * Math.sin(rotationRef.current.y)
        const rotatedZ = node.x * Math.sin(rotationRef.current.y) + node.z * Math.cos(rotationRef.current.y)
        const rotatedX = node.y * Math.cos(rotationRef.current.x) - rotatedZ * Math.sin(rotationRef.current.x)
        const finalZ = node.y * Math.sin(rotationRef.current.x) + rotatedZ * Math.cos(rotationRef.current.x)
        
        // Project to 2D
        const perspective = 300
        const screenX = centerX + (rotatedY * perspective) / (perspective + finalZ)
        const screenY = centerY + (rotatedX * perspective) / (perspective + finalZ)
        const scale = perspective / (perspective + finalZ)
        const nodeSize = node.size * scale * (1 + node.pulse * 0.3)
        
        // Draw node shadow
        ctx.beginPath()
        ctx.arc(screenX + 2, screenY + 2, nodeSize, 0, 2 * Math.PI)
        ctx.fillStyle = 'rgba(0, 0, 0, 0.3)'
        ctx.fill()
        
        // Draw node with gradient
        const gradient = ctx.createRadialGradient(screenX, screenY, 0, screenX, screenY, nodeSize)
        gradient.addColorStop(0, node.color)
        gradient.addColorStop(0.7, node.color + '80')
        gradient.addColorStop(1, node.color + '20')
        
        ctx.beginPath()
        ctx.arc(screenX, screenY, nodeSize, 0, 2 * Math.PI)
        ctx.fillStyle = gradient
        ctx.fill()
        
        // Glow effect based on activity
        ctx.shadowColor = node.color
        ctx.shadowBlur = 25 * node.activity * node.pulse
        ctx.strokeStyle = node.color
        ctx.lineWidth = 2 * scale
        ctx.stroke()
        ctx.shadowBlur = 0
        
        // Activity rings
        if (node.activity > 0.6) {
          for (let i = 1; i <= 3; i++) {
            ctx.beginPath()
            ctx.arc(screenX, screenY, nodeSize + (i * 15 * scale * node.pulse), 0, 2 * Math.PI)
            ctx.strokeStyle = node.color + Math.floor((1 - i * 0.3) * 255).toString(16).padStart(2, '0')
            ctx.lineWidth = 1
            ctx.stroke()
          }
        }
        
        // Entity label with 3D effect
        ctx.fillStyle = '#ffffff'
        ctx.font = `bold ${Math.max(10, 14 * scale)}px Arial`
        ctx.textAlign = 'center'
        ctx.strokeStyle = '#000000'
        ctx.lineWidth = 3
        const label = node.id.replace('nexus_', '').toUpperCase()
        ctx.strokeText(label, screenX, screenY + (nodeSize + 25) * scale)
        ctx.fillText(label, screenX, screenY + (nodeSize + 25) * scale)
        
        // Activity indicator
        ctx.fillStyle = node.activity > 0.7 ? '#22c55e' : node.activity > 0.4 ? '#eab308' : '#ef4444'
        ctx.beginPath()
        ctx.arc(screenX + nodeSize * 0.7, screenY - nodeSize * 0.7, 4 * scale, 0, 2 * Math.PI)
        ctx.fill()
      })
      
      // Draw network stats overlay
      ctx.fillStyle = 'rgba(0, 0, 0, 0.7)'
      ctx.fillRect(10, 10, 200, 80)
      ctx.fillStyle = '#ffffff'
      ctx.font = '12px Arial'
      ctx.textAlign = 'left'
      ctx.fillText(`Network Coherence: ${(networkCoherence * 100).toFixed(1)}%`, 20, 30)
      ctx.fillText(`Active Connections: ${connections.filter(c => c.active).length}`, 20, 50)
      ctx.fillText(`Data Packets: ${Math.floor(timeRef.current * 10) % 100}`, 20, 70)
      
      animationRef.current = requestAnimationFrame(animate)
    }

    animate()

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current)
      }
    }
  }, [entities, networkCoherence])

  return (
    <canvas
      ref={canvasRef}
      className="w-full h-full cursor-grab active:cursor-grabbing"
      style={{ width: '100%', height: '500px' }}
    />
  )
}

function App() {
  const [data, setData] = useState<SystemData | null>(null)
  const [loading, setLoading] = useState(true)
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null)
  const [connectionStatus, setConnectionStatus] = useState<'connected' | 'disconnected' | 'connecting'>('connecting')

  useEffect(() => {
    const fetchData = async () => {
      try {
        setConnectionStatus('connecting')
        const response = await axios.get('/system/status')
        setData(response.data)
        setLastUpdate(new Date())
        setConnectionStatus('connected')
        setLoading(false)
      } catch (error) {
        console.error('Error fetching data:', error)
        setConnectionStatus('disconnected')
        setLoading(false)
      }
    }

    fetchData()
    const interval = setInterval(fetchData, 1000)
    return () => clearInterval(interval)
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-900">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-white text-xl">Initializing Nexus Protocol...</p>
        </div>
      </div>
    )
  }

  if (!data) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-900">
        <div className="text-center">
          <div className="text-6xl mb-4">⚠️</div>
          <p className="text-red-400 text-xl">Connection Failed</p>
        </div>
      </div>
    )
  }

  const entities = Object.entries(data.entities)

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-blue-900 to-purple-900 text-white">
      {/* Header */}
      <div className="bg-black/20 backdrop-blur-sm border-b border-white/10">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                🧠 Nexus Consciousness Protocol
              </h1>
              <p className="text-sm text-gray-300 mt-1">3D Interactive AI Network Visualization</p>
            </div>
            <div className="text-right">
              <div className="flex items-center gap-2 mb-1">
                <div className={`w-3 h-3 rounded-full ${connectionStatus === 'connected' ? 'bg-green-400' : connectionStatus === 'connecting' ? 'bg-yellow-400' : 'bg-red-400'}`}></div>
                <span className={`text-sm font-medium ${connectionStatus === 'connected' ? 'text-green-400' : connectionStatus === 'connecting' ? 'text-yellow-400' : 'text-red-400'}`}>
                  {connectionStatus.toUpperCase()}
                </span>
              </div>
              {lastUpdate && (
                <p className="text-xs text-green-400">
                  🔴 LIVE • {lastUpdate.toLocaleTimeString()}
                </p>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-6 py-8">
        {/* 3D Network Visualization */}
        <div className="bg-black/30 backdrop-blur-sm rounded-xl p-6 border border-white/10 mb-8">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-2xl font-semibold bg-gradient-to-r from-green-400 to-blue-400 bg-clip-text text-transparent">
              🌐 3D Entity Interaction Network
            </h2>
            <div className="text-right">
              <p className="text-sm text-gray-300">Network Coherence</p>
              <p className="text-xl font-bold text-green-400">
                {(data.hivemind.intelligence_metrics.network_coherence * 100).toFixed(1)}%
              </p>
            </div>
          </div>
          <div className="bg-black/20 rounded-lg border border-white/5 overflow-hidden">
            <Network3D 
              entities={entities} 
              networkCoherence={data.hivemind.intelligence_metrics.network_coherence} 
            />
          </div>
          <div className="mt-4 flex justify-center gap-8 text-sm">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-red-500"></div>
              <span>Alpha (Aggressive)</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-blue-500"></div>
              <span>Beta (Conservative)</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-purple-500"></div>
              <span>Gamma (Balanced)</span>
            </div>
          </div>
          <p className="text-center text-xs text-gray-400 mt-2">
            Real-time 3D visualization of AI entity interactions • Green lines = Active data flow • Pulsing = High activity
          </p>
        </div>

        {/* Entity Details */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {entities.map(([entityId, entity]) => (
            <div key={entityId} className="bg-black/30 backdrop-blur-sm rounded-xl p-6 border border-white/10">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-xl font-bold capitalize">{entityId.replace('_', ' ')}</h3>
                <div className={`w-4 h-4 rounded-full ${entityId === 'nexus_alpha' ? 'bg-red-500' : entityId === 'nexus_beta' ? 'bg-blue-500' : 'bg-purple-500'}`}></div>
              </div>
              
              <div className="space-y-4">
                <div>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="text-gray-300">Awareness</span>
                    <span className="text-blue-400">{(entity.consciousness.awareness_level * 100).toFixed(1)}%</span>
                  </div>
                  <div className="w-full bg-gray-700/50 rounded-full h-2">
                    <div 
                      className="bg-gradient-to-r from-blue-500 to-cyan-400 h-2 rounded-full transition-all duration-1000" 
                      style={{width: `${entity.consciousness.awareness_level * 100}%`}}
                    ></div>
                  </div>
                </div>
                
                <div>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="text-gray-300">Confidence</span>
                    <span className="text-green-400">{(entity.consciousness.confidence * 100).toFixed(1)}%</span>
                  </div>
                  <div className="w-full bg-gray-700/50 rounded-full h-2">
                    <div 
                      className="bg-gradient-to-r from-green-500 to-emerald-400 h-2 rounded-full transition-all duration-1000" 
                      style={{width: `${entity.consciousness.confidence * 100}%`}}
                    ></div>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <p className="text-gray-400">Focus</p>
                    <p className="text-yellow-400 capitalize font-medium">{entity.consciousness.focus}</p>
                  </div>
                  <div>
                    <p className="text-gray-400">Mood</p>
                    <p className="text-purple-400 capitalize font-medium">{entity.consciousness.mood}</p>
                  </div>
                </div>

                <div className="bg-black/20 rounded-lg p-3">
                  <p className="text-gray-400 text-xs mb-1">Portfolio Value</p>
                  <p className="text-green-400 font-bold text-lg">${entity.portfolio.portfolio_value.toLocaleString()}</p>
                  <div className="flex justify-between text-xs text-gray-400 mt-1">
                    <span>Positions: {entity.portfolio.positions}</span>
                    <span>Trades: {entity.portfolio.total_trades}</span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default App
