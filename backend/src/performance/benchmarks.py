"""
Performance Benchmarks System
Comprehensive benchmarking for all system components
"""

import time
import psutil
import asyncio
import statistics
from typing import Dict, List, Any, Callable, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import json
import numpy as np
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import tracemalloc

@dataclass
class BenchmarkResult:
    """Benchmark result data model"""
    name: str
    category: str
    iterations: int
    total_time: float
    average_time: float
    min_time: float
    max_time: float
    std_deviation: float
    throughput: float  # Operations per second
    memory_used: float  # MB
    cpu_usage: float  # Percentage
    timestamp: datetime
    metadata: Dict[str, Any]

class PerformanceBenchmark:
    """Comprehensive performance benchmarking system"""
    
    def __init__(self):
        self.results: List[BenchmarkResult] = []
        self.baselines: Dict[str, BenchmarkResult] = {}
        
    def benchmark_function(
        self,
        func: Callable,
        name: str,
        category: str = "general",
        iterations: int = 100,
        warmup_iterations: int = 10,
        args: tuple = (),
        kwargs: dict = None
    ) -> BenchmarkResult:
        """Benchmark a single function"""
        
        if kwargs is None:
            kwargs = {}
        
        # Warmup runs
        for _ in range(warmup_iterations):
            func(*args, **kwargs)
        
        # Start monitoring
        tracemalloc.start()
        process = psutil.Process()
        
        times = []
        cpu_percentages = []
        
        for _ in range(iterations):
            # CPU usage before
            cpu_before = process.cpu_percent()
            
            # Time the function
            start_time = time.perf_counter()
            func(*args, **kwargs)
            end_time = time.perf_counter()
            
            # CPU usage after
            cpu_after = process.cpu_percent()
            
            times.append(end_time - start_time)
            cpu_percentages.append((cpu_before + cpu_after) / 2)
        
        # Get memory usage
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        # Calculate statistics
        total_time = sum(times)
        average_time = statistics.mean(times)
        min_time = min(times)
        max_time = max(times)
        std_dev = statistics.stdev(times) if len(times) > 1 else 0
        throughput = iterations / total_time
        memory_mb = peak / 1024 / 1024
        avg_cpu = statistics.mean(cpu_percentages)
        
        result = BenchmarkResult(
            name=name,
            category=category,
            iterations=iterations,
            total_time=total_time,
            average_time=average_time,
            min_time=min_time,
            max_time=max_time,
            std_deviation=std_dev,
            throughput=throughput,
            memory_used=memory_mb,
            cpu_usage=avg_cpu,
            timestamp=datetime.now(),
            metadata={}
        )
        
        self.results.append(result)
        return result
    
    async def benchmark_async_function(
        self,
        func: Callable,
        name: str,
        category: str = "async",
        iterations: int = 100,
        warmup_iterations: int = 10,
        args: tuple = (),
        kwargs: dict = None
    ) -> BenchmarkResult:
        """Benchmark an async function"""
        
        if kwargs is None:
            kwargs = {}
        
        # Warmup runs
        for _ in range(warmup_iterations):
            await func(*args, **kwargs)
        
        # Start monitoring
        tracemalloc.start()
        process = psutil.Process()
        
        times = []
        cpu_percentages = []
        
        for _ in range(iterations):
            # CPU usage before
            cpu_before = process.cpu_percent()
            
            # Time the function
            start_time = time.perf_counter()
            await func(*args, **kwargs)
            end_time = time.perf_counter()
            
            # CPU usage after
            cpu_after = process.cpu_percent()
            
            times.append(end_time - start_time)
            cpu_percentages.append((cpu_before + cpu_after) / 2)
        
        # Get memory usage
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        # Calculate statistics
        total_time = sum(times)
        average_time = statistics.mean(times)
        min_time = min(times)
        max_time = max(times)
        std_dev = statistics.stdev(times) if len(times) > 1 else 0
        throughput = iterations / total_time
        memory_mb = peak / 1024 / 1024
        avg_cpu = statistics.mean(cpu_percentages)
        
        result = BenchmarkResult(
            name=name,
            category=category,
            iterations=iterations,
            total_time=total_time,
            average_time=average_time,
            min_time=min_time,
            max_time=max_time,
            std_deviation=std_dev,
            throughput=throughput,
            memory_used=memory_mb,
            cpu_usage=avg_cpu,
            timestamp=datetime.now(),
            metadata={}
        )
        
        self.results.append(result)
        return result
    
    def benchmark_concurrent_operations(
        self,
        func: Callable,
        name: str,
        workers: int = 4,
        tasks_per_worker: int = 25,
        use_processes: bool = False
    ) -> BenchmarkResult:
        """Benchmark concurrent operations"""
        
        executor_class = ProcessPoolExecutor if use_processes else ThreadPoolExecutor
        
        tracemalloc.start()
        process = psutil.Process()
        cpu_before = process.cpu_percent()
        
        start_time = time.perf_counter()
        
        with executor_class(max_workers=workers) as executor:
            futures = []
            for _ in range(workers * tasks_per_worker):
                future = executor.submit(func)
                futures.append(future)
            
            # Wait for all tasks to complete
            for future in futures:
                future.result()
        
        end_time = time.perf_counter()
        
        cpu_after = process.cpu_percent()
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        total_time = end_time - start_time
        total_tasks = workers * tasks_per_worker
        
        result = BenchmarkResult(
            name=name,
            category="concurrent",
            iterations=total_tasks,
            total_time=total_time,
            average_time=total_time / total_tasks,
            min_time=total_time / total_tasks,  # Approximation
            max_time=total_time / total_tasks,  # Approximation
            std_deviation=0,
            throughput=total_tasks / total_time,
            memory_used=peak / 1024 / 1024,
            cpu_usage=(cpu_before + cpu_after) / 2,
            timestamp=datetime.now(),
            metadata={
                "workers": workers,
                "tasks_per_worker": tasks_per_worker,
                "use_processes": use_processes
            }
        )
        
        self.results.append(result)
        return result
    
    def set_baseline(self, name: str, result: BenchmarkResult):
        """Set a baseline for comparison"""
        self.baselines[name] = result
    
    def compare_with_baseline(self, name: str, result: BenchmarkResult) -> Dict[str, float]:
        """Compare a result with its baseline"""
        
        if name not in self.baselines:
            return {}
        
        baseline = self.baselines[name]
        
        comparison = {
            "time_improvement": ((baseline.average_time - result.average_time) / baseline.average_time) * 100,
            "throughput_improvement": ((result.throughput - baseline.throughput) / baseline.throughput) * 100,
            "memory_improvement": ((baseline.memory_used - result.memory_used) / baseline.memory_used) * 100,
            "cpu_improvement": ((baseline.cpu_usage - result.cpu_usage) / baseline.cpu_usage) * 100
        }
        
        return comparison
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive benchmark report"""
        
        if not self.results:
            return {"error": "No benchmark results available"}
        
        # Group results by category
        categories = {}
        for result in self.results:
            if result.category not in categories:
                categories[result.category] = []
            categories[result.category].append(result)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "total_benchmarks": len(self.results),
            "categories": {}
        }
        
        for category, results in categories.items():
            # Calculate category statistics
            avg_times = [r.average_time for r in results]
            throughputs = [r.throughput for r in results]
            memory_usage = [r.memory_used for r in results]
            cpu_usage = [r.cpu_usage for r in results]
            
            report["categories"][category] = {
                "count": len(results),
                "average_time": statistics.mean(avg_times),
                "average_throughput": statistics.mean(throughputs),
                "average_memory_mb": statistics.mean(memory_usage),
                "average_cpu_percent": statistics.mean(cpu_usage),
                "benchmarks": [asdict(r) for r in results]
            }
        
        # Add comparisons with baselines
        if self.baselines:
            report["baseline_comparisons"] = {}
            for name, baseline in self.baselines.items():
                # Find matching results
                matching_results = [r for r in self.results if r.name == name]
                if matching_results:
                    latest_result = matching_results[-1]
                    comparison = self.compare_with_baseline(name, latest_result)
                    report["baseline_comparisons"][name] = comparison
        
        return report
    
    def save_report(self, filepath: str):
        """Save benchmark report to file"""
        
        report = self.generate_report()
        
        # Convert datetime objects to strings
        def convert_datetime(obj):
            if isinstance(obj, datetime):
                return obj.isoformat()
            return obj
        
        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2, default=convert_datetime)
        
        return filepath

class SystemBenchmarks:
    """Specific benchmarks for the arbitrage system"""
    
    def __init__(self):
        self.benchmark = PerformanceBenchmark()
    
    def benchmark_arbitrage_detection(self, iterations: int = 100) -> BenchmarkResult:
        """Benchmark arbitrage opportunity detection"""
        
        def detect_opportunity():
            # Simulate arbitrage detection
            prices = np.random.uniform(100, 200, size=(10, 2))
            spreads = prices[:, 1] - prices[:, 0]
            opportunities = spreads > 2
            return opportunities.sum()
        
        return self.benchmark.benchmark_function(
            detect_opportunity,
            name="arbitrage_detection",
            category="core",
            iterations=iterations
        )
    
    def benchmark_flash_loan_execution(self, iterations: int = 50) -> BenchmarkResult:
        """Benchmark flash loan execution simulation"""
        
        def execute_flash_loan():
            # Simulate flash loan execution
            loan_amount = np.random.uniform(10000, 100000)
            gas_price = np.random.uniform(20, 100)
            slippage = np.random.uniform(0.001, 0.01)
            
            # Simulate calculations
            fee = loan_amount * 0.0009
            gas_cost = gas_price * 200000 / 1e9
            expected_profit = loan_amount * 0.002
            net_profit = expected_profit - fee - gas_cost - (loan_amount * slippage)
            
            return net_profit > 0
        
        return self.benchmark.benchmark_function(
            execute_flash_loan,
            name="flash_loan_execution",
            category="core",
            iterations=iterations
        )
    
    def benchmark_ai_prediction(self, iterations: int = 100) -> BenchmarkResult:
        """Benchmark AI model prediction"""
        
        def predict_price():
            # Simulate AI prediction
            features = np.random.randn(100, 20)
            weights = np.random.randn(20, 1)
            prediction = np.dot(features, weights)
            return prediction.mean()
        
        return self.benchmark.benchmark_function(
            predict_price,
            name="ai_prediction",
            category="ai",
            iterations=iterations
        )
    
    def benchmark_risk_calculation(self, iterations: int = 100) -> BenchmarkResult:
        """Benchmark risk calculation"""
        
        def calculate_risk():
            # Simulate risk calculation
            portfolio_value = np.random.uniform(10000, 100000, 10)
            returns = np.random.randn(10) * 0.02
            
            # Calculate VaR
            sorted_returns = np.sort(returns)
            var_95 = sorted_returns[int(0.05 * len(sorted_returns))]
            
            # Calculate Sharpe ratio
            sharpe = returns.mean() / returns.std() if returns.std() > 0 else 0
            
            return {"var": var_95, "sharpe": sharpe}
        
        return self.benchmark.benchmark_function(
            calculate_risk,
            name="risk_calculation",
            category="risk",
            iterations=iterations
        )
    
    async def benchmark_websocket_latency(self, iterations: int = 100) -> BenchmarkResult:
        """Benchmark WebSocket message latency"""
        
        async def send_receive_message():
            # Simulate WebSocket communication
            await asyncio.sleep(0.001)  # Simulate network latency
            message = {"type": "price_update", "data": np.random.randn(10).tolist()}
            serialized = json.dumps(message)
            deserialized = json.loads(serialized)
            return len(deserialized["data"])
        
        return await self.benchmark.benchmark_async_function(
            send_receive_message,
            name="websocket_latency",
            category="network",
            iterations=iterations
        )
    
    def benchmark_database_operations(self, iterations: int = 50) -> BenchmarkResult:
        """Benchmark database operations"""
        
        def db_operation():
            # Simulate database operations
            data = {
                "id": np.random.randint(1, 1000000),
                "timestamp": datetime.now().isoformat(),
                "profit": np.random.uniform(-100, 1000),
                "gas_cost": np.random.uniform(10, 100),
                "metadata": {"strategy": "arbitrage", "pair": "ETH/USDT"}
            }
            
            # Simulate serialization/deserialization
            serialized = json.dumps(data)
            deserialized = json.loads(serialized)
            
            # Simulate index lookup
            index_key = f"{data['id']}_{data['timestamp']}"
            
            return len(serialized)
        
        return self.benchmark.benchmark_function(
            db_operation,
            name="database_operations",
            category="database",
            iterations=iterations
        )
    
    def run_all_benchmarks(self) -> Dict[str, Any]:
        """Run all system benchmarks"""
        
        print("Running system benchmarks...")
        
        # Core benchmarks
        self.benchmark_arbitrage_detection()
        self.benchmark_flash_loan_execution()
        
        # AI benchmarks
        self.benchmark_ai_prediction()
        
        # Risk benchmarks
        self.benchmark_risk_calculation()
        
        # Database benchmarks
        self.benchmark_database_operations()
        
        # Concurrent benchmarks
        self.benchmark.benchmark_concurrent_operations(
            lambda: sum(range(1000)),
            name="concurrent_calculations",
            workers=4,
            tasks_per_worker=25
        )
        
        # Generate and save report
        report = self.benchmark.generate_report()
        self.benchmark.save_report("benchmark_report.json")
        
        print("Benchmarks complete!")
        return report

# Performance targets
PERFORMANCE_TARGETS = {
    "arbitrage_detection": {
        "max_average_time": 0.001,  # 1ms
        "min_throughput": 1000  # 1000 ops/sec
    },
    "flash_loan_execution": {
        "max_average_time": 0.01,  # 10ms
        "min_throughput": 100  # 100 ops/sec
    },
    "ai_prediction": {
        "max_average_time": 0.005,  # 5ms
        "min_throughput": 200  # 200 ops/sec
    },
    "risk_calculation": {
        "max_average_time": 0.002,  # 2ms
        "min_throughput": 500  # 500 ops/sec
    },
    "websocket_latency": {
        "max_average_time": 0.002,  # 2ms
        "min_throughput": 500  # 500 ops/sec
    },
    "database_operations": {
        "max_average_time": 0.005,  # 5ms
        "min_throughput": 200  # 200 ops/sec
    }
}

def validate_performance(results: List[BenchmarkResult]) -> Dict[str, bool]:
    """Validate performance against targets"""
    
    validation = {}
    
    for result in results:
        if result.name in PERFORMANCE_TARGETS:
            targets = PERFORMANCE_TARGETS[result.name]
            
            passed = True
            if "max_average_time" in targets:
                passed = passed and result.average_time <= targets["max_average_time"]
            
            if "min_throughput" in targets:
                passed = passed and result.throughput >= targets["min_throughput"]
            
            validation[result.name] = passed
    
    return validation
