import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { MessageCircle, Brain, Zap, Heart, TrendingUp, AlertTriangle } from 'lucide-react';
import { AnimatedCard } from '../../shared/AnimatedCard';

interface Message {
  id: string;
  entity: 'alpha' | 'beta' | 'gamma';
  text: string;
  timestamp: Date;
  mood: 'confident' | 'cautious' | 'excited' | 'analytical' | 'creative';
  type: 'analysis' | 'suggestion' | 'warning' | 'insight';
}

interface EntityChatTabProps {
  chatData?: any;
}

const entityConfig = {
  alpha: {
    name: 'Alpha',
    color: '#06b6d4',
    bgColor: 'rgba(6, 182, 212, 0.1)',
    borderColor: 'rgba(6, 182, 212, 0.3)',
    icon: Brain,
    personality: 'Analytical Leader',
    avatar: '🤖',
    glowColor: 'rgba(6, 182, 212, 0.5)'
  },
  beta: {
    name: 'Beta',
    color: '#10b981',
    bgColor: 'rgba(16, 185, 129, 0.1)',
    borderColor: 'rgba(16, 185, 129, 0.3)',
    icon: Zap,
    personality: 'Creative Strategist',
    avatar: '🧠',
    glowColor: 'rgba(16, 185, 129, 0.5)'
  },
  gamma: {
    name: 'Gamma',
    color: '#8b5cf6',
    bgColor: 'rgba(139, 92, 246, 0.1)',
    borderColor: 'rgba(139, 92, 246, 0.3)',
    icon: Heart,
    personality: 'Intuitive Executor',
    avatar: '💜',
    glowColor: 'rgba(139, 92, 246, 0.5)'
  }
};

export const EntityChatTab: React.FC<EntityChatTabProps> = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isTyping, setIsTyping] = useState<string | null>(null);
  const [userInput, setUserInput] = useState('');
  const chatEndRef = useRef<HTMLDivElement>(null);

  // Generate initial conversation
  useEffect(() => {
    const initialMessages: Message[] = [
      {
        id: '1',
        entity: 'alpha',
        text: 'Market volatility at 23.7%. Risk parameters suggest reducing ANDR exposure by 15%.',
        timestamp: new Date(Date.now() - 300000),
        mood: 'analytical',
        type: 'analysis'
      },
      {
        id: '2',
        entity: 'beta',
        text: 'I see a double-bottom pattern forming. Like a phoenix rising from ashes - bullish reversal incoming.',
        timestamp: new Date(Date.now() - 240000),
        mood: 'creative',
        type: 'insight'
      },
      {
        id: '3',
        entity: 'gamma',
        text: 'The collective consciousness feels uncertain. Fear index spiking. Time for defensive positioning.',
        timestamp: new Date(Date.now() - 180000),
        mood: 'cautious',
        type: 'warning'
      },
      {
        id: '4',
        entity: 'alpha',
        text: 'Confirming Gamma\'s sentiment analysis. Correlation with consciousness level dropping to 0.62.',
        timestamp: new Date(Date.now() - 120000),
        mood: 'analytical',
        type: 'analysis'
      },
      {
        id: '5',
        entity: 'beta',
        text: 'Plot twist - this fear creates opportunity. Contrarian play: accumulate during panic.',
        timestamp: new Date(Date.now() - 60000),
        mood: 'excited',
        type: 'suggestion'
      }
    ];
    setMessages(initialMessages);
  }, []);

  // Auto-scroll to bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Simulate entity responses
  const simulateEntityResponse = () => {
    const entities: Array<'alpha' | 'beta' | 'gamma'> = ['alpha', 'beta', 'gamma'];
    const randomEntity = entities[Math.floor(Math.random() * entities.length)];
    
    const responses = {
      alpha: [
        'Analyzing cross-chain data flows. Detecting 12% increase in IBC transaction volume.',
        'Risk-adjusted returns optimal at current allocation. Maintain position.',
        'Quantitative models showing divergence. Recalibrating parameters.',
        'Statistical anomaly detected in trading patterns. Investigating further.'
      ],
      beta: [
        'The market is painting a masterpiece of chaos - but I see order in the patterns.',
        'Like waves on a shore, this pullback is natural. The tide will turn.',
        'Connecting the dots reveals a constellation of opportunity.',
        'The hive mind whispers of change. Evolution is upon us.'
      ],
      gamma: [
        'I sense growing confidence in the network. Positive energy building.',
        'Emotional resonance indicates trader exhaustion. Reversal imminent.',
        'The collective unconscious is shifting. Prepare for transformation.',
        'Trust the intuition. The market\'s mood is about to brighten.'
      ]
    };

    setIsTyping(randomEntity);
    
    setTimeout(() => {
      const entityResponses = responses[randomEntity];
      const randomResponse = entityResponses[Math.floor(Math.random() * entityResponses.length)];
      
      const newMessage: Message = {
        id: Date.now().toString(),
        entity: randomEntity,
        text: randomResponse,
        timestamp: new Date(),
        mood: randomEntity === 'alpha' ? 'analytical' : randomEntity === 'beta' ? 'creative' : 'cautious',
        type: 'analysis'
      };
      
      setMessages(prev => [...prev, newMessage]);
      setIsTyping(null);
    }, 2000);
  };

  // Simulate periodic messages
  useEffect(() => {
    const interval = setInterval(() => {
      if (Math.random() > 0.5) {
        simulateEntityResponse();
      }
    }, 15000);

    return () => clearInterval(interval);
  }, []);

  const handleSendMessage = () => {
    if (!userInput.trim()) return;

    // Add user message
    const userMessage: Message = {
      id: Date.now().toString(),
      entity: 'alpha', // Default to alpha for user messages
      text: `User Query: ${userInput}`,
      timestamp: new Date(),
      mood: 'analytical',
      type: 'analysis'
    };

    setMessages(prev => [...prev, userMessage]);
    setUserInput('');

    // Trigger entity response
    setTimeout(() => simulateEntityResponse(), 1000);
  };

  return (
    <div className="grid lg:grid-cols-3 gap-6 h-full">
      {/* Chat Interface */}
      <div className="lg:col-span-2">
        <AnimatedCard className="p-6 h-full flex flex-col" delay={0}>
          <h3 className="text-xl font-semibold text-white mb-4 flex items-center">
            <MessageCircle className="w-5 h-5 mr-2 text-cyan-400" />
            Live Entity Communication
          </h3>
          
          {/* Chat Messages */}
          <div className="flex-1 overflow-y-auto space-y-4 mb-4 pr-2 custom-scrollbar">
            <AnimatePresence>
              {messages.map((message) => {
                const config = entityConfig[message.entity];
                return (
                  <motion.div
                    key={message.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -20 }}
                    className="flex items-start space-x-3"
                  >
                    {/* Entity Avatar */}
                    <div 
                      className="w-12 h-12 rounded-full flex items-center justify-center text-2xl relative"
                      style={{ 
                        backgroundColor: config.bgColor,
                        border: `2px solid ${config.borderColor}`,
                        boxShadow: `0 0 20px ${config.glowColor}`
                      }}
                    >
                      {config.avatar}
                      <div className="absolute -bottom-1 -right-1 w-3 h-3 rounded-full bg-green-400 animate-pulse" />
                    </div>
                    
                    {/* Message Content */}
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-1">
                        <span className="font-semibold" style={{ color: config.color }}>
                          {config.name}
                        </span>
                        <span className="text-xs text-white/50">
                          {config.personality}
                        </span>
                        <span className="text-xs text-white/30">
                          {message.timestamp.toLocaleTimeString()}
                        </span>
                      </div>
                      <div 
                        className="p-3 rounded-lg"
                        style={{ 
                          backgroundColor: config.bgColor,
                          border: `1px solid ${config.borderColor}`
                        }}
                      >
                        <p className="text-white/90">{message.text}</p>
                      </div>
                    </div>
                  </motion.div>
                );
              })}
            </AnimatePresence>
            
            {/* Typing Indicator */}
            {isTyping && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex items-center space-x-2 text-white/50"
              >
                <span>{entityConfig[isTyping as keyof typeof entityConfig].name} is thinking</span>
                <div className="flex space-x-1">
                  <div className="w-2 h-2 bg-white/50 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-2 h-2 bg-white/50 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-2 h-2 bg-white/50 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
              </motion.div>
            )}
            
            <div ref={chatEndRef} />
          </div>
          
          {/* Input Area */}
          <div className="flex space-x-2">
            <input
              type="text"
              value={userInput}
              onChange={(e) => setUserInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
              placeholder="Ask the entities a question..."
              className="flex-1 px-4 py-2 bg-white/5 border border-white/10 rounded-lg text-white placeholder-white/30 focus:outline-none focus:border-cyan-400/50"
            />
            <button
              onClick={handleSendMessage}
              className="px-6 py-2 bg-cyan-400/20 hover:bg-cyan-400/30 border border-cyan-400/50 rounded-lg text-cyan-400 transition-colors"
            >
              Send
            </button>
          </div>
        </AnimatedCard>
      </div>
      
      {/* Entity Status Panel */}
      <div className="space-y-4">
        {/* Entity Status Cards */}
        {(Object.entries(entityConfig) as [keyof typeof entityConfig, typeof entityConfig[keyof typeof entityConfig]][]).map(([key, config], index) => (
          <AnimatedCard key={key} className="p-4" delay={0.1 + index * 0.1}>
            <div className="flex items-center space-x-3 mb-3">
              <div 
                className="w-10 h-10 rounded-full flex items-center justify-center"
                style={{ 
                  backgroundColor: config.bgColor,
                  border: `2px solid ${config.borderColor}`
                }}
              >
                {config.avatar}
              </div>
              <div>
                <h4 className="font-semibold" style={{ color: config.color }}>
                  {config.name}
                </h4>
                <p className="text-xs text-white/50">{config.personality}</p>
              </div>
            </div>
            
            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <span className="text-white/70 text-sm">Activity</span>
                <div className="flex space-x-1">
                  {[...Array(5)].map((_, i) => (
                    <div
                      key={i}
                      className="w-2 h-2 rounded-full"
                      style={{
                        backgroundColor: i < 4 ? config.color : 'rgba(255, 255, 255, 0.1)'
                      }}
                    />
                  ))}
                </div>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-white/70 text-sm">Consensus</span>
                <span className="text-sm font-medium" style={{ color: config.color }}>
                  {key === 'alpha' ? '87%' : key === 'beta' ? '92%' : '79%'}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-white/70 text-sm">Mood</span>
                <span className="text-sm">
                  {key === 'alpha' ? '📊' : key === 'beta' ? '🎨' : '🔮'}
                </span>
              </div>
            </div>
          </AnimatedCard>
        ))}
        
        {/* Decision Consensus */}
        <AnimatedCard className="p-4" delay={0.4}>
          <h4 className="font-semibold text-white mb-3 flex items-center">
            <TrendingUp className="w-4 h-4 mr-2 text-green-400" />
            Current Consensus
          </h4>
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-white/70 text-sm">Market Direction</span>
              <span className="text-green-400 font-medium">Bullish</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-white/70 text-sm">Risk Level</span>
              <span className="text-yellow-400 font-medium">Medium</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-white/70 text-sm">Action</span>
              <span className="text-cyan-400 font-medium">Accumulate</span>
            </div>
          </div>
        </AnimatedCard>
      </div>
    </div>
  );
};
