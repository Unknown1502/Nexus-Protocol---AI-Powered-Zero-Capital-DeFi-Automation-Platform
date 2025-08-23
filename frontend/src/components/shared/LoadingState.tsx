import React from 'react';
import { motion } from 'framer-motion';
import { Brain, Loader2 } from 'lucide-react';

interface LoadingStateProps {
  message?: string;
}

export const LoadingState: React.FC<LoadingStateProps> = ({ message = 'Initializing consciousness...' }) => {
  return (
    <div className="flex flex-col items-center justify-center min-h-[400px] space-y-6">
      <motion.div
        className="relative"
        animate={{
          scale: [1, 1.1, 1],
        }}
        transition={{
          duration: 2,
          repeat: Infinity,
          ease: "easeInOut"
        }}
      >
        <Brain className="w-16 h-16 text-cyan-400" />
        <motion.div
          className="absolute inset-0 rounded-full bg-cyan-400/20 blur-xl"
          animate={{
            scale: [1, 1.5, 1],
            opacity: [0.5, 0.2, 0.5],
          }}
          transition={{
            duration: 2,
            repeat: Infinity,
            ease: "easeInOut"
          }}
        />
      </motion.div>
      
      <div className="text-center space-y-2">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
        >
          <Loader2 className="w-6 h-6 text-purple-400 mx-auto" />
        </motion.div>
        <p className="text-white/70 text-sm">{message}</p>
      </div>
      
      {/* Loading dots */}
      <div className="flex space-x-2">
        {[0, 1, 2].map((i) => (
          <motion.div
            key={i}
            className="w-2 h-2 bg-cyan-400 rounded-full"
            animate={{
              y: [0, -10, 0],
              opacity: [0.3, 1, 0.3],
            }}
            transition={{
              duration: 1,
              repeat: Infinity,
              delay: i * 0.2,
              ease: "easeInOut"
            }}
          />
        ))}
      </div>
    </div>
  );
};

interface ErrorStateProps {
  message?: string;
  onRetry?: () => void;
}

export const ErrorState: React.FC<ErrorStateProps> = ({ 
  message = 'Connection to consciousness network failed', 
  onRetry 
}) => {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      className="flex flex-col items-center justify-center min-h-[400px] space-y-6"
    >
      <div className="relative">
        <motion.div
          animate={{
            rotate: [0, 10, -10, 0],
          }}
          transition={{
            duration: 0.5,
            repeat: 3,
          }}
        >
          <Brain className="w-16 h-16 text-red-400" />
        </motion.div>
        <div className="absolute inset-0 rounded-full bg-red-400/20 blur-xl animate-pulse" />
      </div>
      
      <div className="text-center space-y-4">
        <p className="text-red-400 font-medium">{message}</p>
        {onRetry && (
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={onRetry}
            className="px-6 py-2 bg-red-400/20 border border-red-400/50 rounded-lg text-red-400 hover:bg-red-400/30 transition-colors"
          >
            Retry Connection
          </motion.button>
        )}
      </div>
    </motion.div>
  );
};
