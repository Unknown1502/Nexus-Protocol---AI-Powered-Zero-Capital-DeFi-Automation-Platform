"""
Nexus Protocol - Real Implementation Runner
This script runs the actual implementation with real data and models
"""

import asyncio
import logging
import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('nexus_protocol.log')
    ]
)

logger = logging.getLogger(__name__)

async def run_demo_mode():
    """
    Run in demo mode with all real components
    """
    logger.info("=" * 60)
    logger.info("🚀 NEXUS PROTOCOL - REAL IMPLEMENTATION")
    logger.info("=" * 60)
    
    try:
        # Import the integration module
        from src.core.nexus_integration import NexusProtocolIntegration
        
        # Create integration instance
        nexus = NexusProtocolIntegration()
        
        # Initialize all components
        logger.info("\n📦 Initializing Components...")
        await nexus.initialize()
        
        # Show initial status
        logger.info("\n📊 System Status:")
        logger.info(f"  • Entities: {list(nexus.entities.keys())}")
        logger.info(f"  • Trading Symbols: {nexus.trading_symbols}")
        logger.info(f"  • Initial Balance: ${nexus.trading_engine.balance:,.2f}")
        logger.info(f"  • Update Interval: {nexus.trading_interval}s")
        
        # Run demo cycles
        logger.info("\n🔄 Running Demo Trading Cycles...")
        logger.info("  (Press Ctrl+C to stop)\n")
        
        cycle_count = 0
        while True:
            cycle_count += 1
            logger.info(f"\n{'='*50}")
            logger.info(f"📈 Trading Cycle #{cycle_count}")
            logger.info(f"{'='*50}")
            
            # Run trading cycle
            await nexus.run_trading_cycle()
            
            # Show performance
            status = nexus.trading_engine.get_account_status()
            logger.info(f"\n💰 Performance Update:")
            logger.info(f"  • Balance: ${status['balance']:,.2f}")
            logger.info(f"  • Total PnL: ${status['total_pnl']:,.2f}")
            logger.info(f"  • Win Rate: {status['win_rate']:.1%}")
            logger.info(f"  • Open Positions: {len(status['positions'])}")
            logger.info(f"  • Total Trades: {nexus.total_trades}")
            
            # Wait before next cycle
            logger.info(f"\n⏳ Waiting {nexus.trading_interval}s for next cycle...")
            await asyncio.sleep(nexus.trading_interval)
            
    except KeyboardInterrupt:
        logger.info("\n\n⏹️ Stopping Nexus Protocol...")
    except Exception as e:
        logger.error(f"\n❌ Error: {e}", exc_info=True)
    finally:
        logger.info("\n👋 Nexus Protocol shutdown complete")

async def run_quick_test():
    """
    Run a quick test of all components
    """
    logger.info("=" * 60)
    logger.info("🧪 NEXUS PROTOCOL - COMPONENT TEST")
    logger.info("=" * 60)
    
    results = {
        "Market Data": "❌",
        "Sentiment Analysis": "❌",
        "Pattern Recognition": "❌",
        "Emotion Classifier": "❌",
        "Trading Engine": "❌",
        "Database": "❌"
    }
    
    try:
        # Test Market Data
        logger.info("\n1️⃣ Testing Market Data Collector...")
        from src.data.collectors.real_market_data import RealMarketDataCollector
        collector = RealMarketDataCollector()
        await collector.initialize()
        data = await collector.fetch_market_data('bitcoin')
        if data and data.price > 0:
            results["Market Data"] = "✅"
            logger.info(f"   ✅ BTC Price: ${data.price:,.2f}")
        
        # Test Sentiment Analysis
        logger.info("\n2️⃣ Testing Sentiment Analyzer...")
        from src.data.collectors.sentiment_analyzer import RealSentimentAnalyzer
        analyzer = RealSentimentAnalyzer()
        await analyzer.initialize()
        sentiment = await analyzer.analyze_market_sentiment('bitcoin')
        if sentiment:
            results["Sentiment Analysis"] = "✅"
            logger.info(f"   ✅ Sentiment: {sentiment.sentiment_label} ({sentiment.overall_sentiment:.2f})")
        
        # Test Pattern Recognition
        logger.info("\n3️⃣ Testing Pattern Recognition...")
        from src.consciousness.neural_networks.real_pattern_recognition import RealPatternRecognition
        pattern_rec = RealPatternRecognition()
        prices = [45000 + i*100 for i in range(50)]
        patterns = await pattern_rec.detect_patterns(prices, '1h')
        if patterns:
            results["Pattern Recognition"] = "✅"
            logger.info(f"   ✅ Patterns Detected: {len(patterns)}")
        
        # Test Emotion Classifier
        logger.info("\n4️⃣ Testing Emotion Classifier...")
        from src.consciousness.neural_networks.trained_emotion_classifier import TrainedEmotionClassifier
        classifier = TrainedEmotionClassifier()
        emotions = await classifier.classify_market_emotions(
            {'price': 45000, 'volume_24h': 1000000, 'price_change_24h': 2.5},
            {'overall_sentiment': 0.6, 'fear_greed_index': 65}
        )
        if emotions:
            results["Emotion Classifier"] = "✅"
            logger.info(f"   ✅ Emotions: {list(emotions.keys())[:3]}")
        
        # Test Trading Engine
        logger.info("\n5️⃣ Testing Trading Engine...")
        from src.defi.trading.real_trading_engine import RealTradingEngine
        engine = RealTradingEngine(initial_balance=100000)
        await engine.initialize()
        status = engine.get_account_status()
        if status['balance'] > 0:
            results["Trading Engine"] = "✅"
            logger.info(f"   ✅ Balance: ${status['balance']:,.2f}")
        
        # Test Database
        logger.info("\n6️⃣ Testing Database...")
        from src.database.database_manager import DatabaseManager
        db = DatabaseManager()
        await db.initialize()
        await db.save_market_data({
            'symbol': 'bitcoin',
            'price': 45000,
            'volume': 1000000,
            'timestamp': '2024-01-01T00:00:00'
        })
        results["Database"] = "✅"
        logger.info(f"   ✅ Database initialized and working")
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
    
    # Show results
    logger.info("\n" + "=" * 60)
    logger.info("📋 TEST RESULTS:")
    for component, status in results.items():
        logger.info(f"  {status} {component}")
    
    passed = sum(1 for s in results.values() if s == "✅")
    total = len(results)
    logger.info(f"\n🎯 Score: {passed}/{total} components working")
    
    if passed == total:
        logger.info("🎉 All components working! Ready for hackathon!")
    elif passed >= total * 0.7:
        logger.info("⚠️ Most components working. Fix remaining issues.")
    else:
        logger.info("❌ Several components need fixing.")

async def main():
    """
    Main entry point
    """
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║            NEXUS CONSCIOUSNESS PROTOCOL                 ║
    ║         Real Implementation with Live Data              ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    
    Select Mode:
    1. Run Full Demo (Live Trading)
    2. Quick Component Test
    3. Exit
    """)
    
    choice = input("Enter choice (1-3): ").strip()
    
    if choice == "1":
        await run_demo_mode()
    elif choice == "2":
        await run_quick_test()
    else:
        print("Exiting...")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nShutdown complete.")
