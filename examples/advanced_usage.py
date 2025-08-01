"""
Advanced usage example for Network Accelerator
"""

import asyncio
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from network_accelerator import NetworkAccelerator
from network_accelerator.config.settings import AcceleratorConfig
from network_accelerator.core.router import RoutingStrategy
from network_accelerator.utils.compression import CompressionAlgorithm
from network_accelerator.utils.encryption import EncryptionLevel


async def load_balancing_example():
    """Load balancing and routing example"""
    print("⚖️  Load Balancing Example")
    print("=" * 40)
    
    config = AcceleratorConfig(
        max_connections=100,
        routing_strategy=RoutingStrategy.WEIGHTED_ROUND_ROBIN,
        enable_prometheus=False
    )
    
    async with NetworkAccelerator(config) as accelerator:
        # Configure multiple routes with different weights
        accelerator.add_route(
            ".*api\\.example\\.com.*",
            ["api-primary.example.com:8080", "api-secondary.example.com:8080"],
            weights=[2.0, 1.0]  # Primary gets twice the traffic
        )
        
        accelerator.add_route(
            ".*cdn\\.example\\.com.*",
            ["cdn1.example.com:80", "cdn2.example.com:80", "cdn3.example.com:80"],
            weights=[1.0, 1.0, 1.0]  # Equal distribution
        )
        
        print("✅ Load balancing routes configured")
        
        # Simulate multiple requests
        urls = [
            "https://api.example.com/users",
            "https://api.example.com/products",
            "https://cdn.example.com/images/logo.png",
            "https://cdn.example.com/css/style.css"
        ]
        
        print("📡 Simulating load balanced requests...")
        
        for url in urls:
            try:
                route = await accelerator.router.get_optimal_route(url)
                print(f"  {url} -> {route}")
            except Exception as e:
                print(f"  ❌ Error routing {url}: {e}")


async def performance_monitoring_example():
    """Performance monitoring example"""
    print("\n📊 Performance Monitoring Example")
    print("=" * 40)
    
    config = AcceleratorConfig(
        enable_prometheus=True,
        metrics_retention=1000,
        collection_interval=0.5
    )
    
    async with NetworkAccelerator(config) as accelerator:
        # Start monitoring
        print("🔍 Starting performance monitoring...")
        
        # Simulate load
        async def make_requests():
            urls = [
                "https://httpbin.org/delay/1",
                "https://httpbin.org/delay/2",
                "https://httpbin.org/status/200",
                "https://httpbin.org/status/500"
            ]
            
            for i in range(10):
                for url in urls:
                    try:
                        await accelerator.accelerate_request("GET", url)
                        await asyncio.sleep(0.1)
                    except Exception as e:
                        print(f"Request failed: {e}")
        
        # Run requests in background
        request_task = asyncio.create_task(make_requests())
        
        # Monitor performance
        for i in range(10):
            metrics = await accelerator.get_performance_metrics()
            
            system = metrics['monitor_metrics']['system']
            network = metrics['monitor_metrics']['network']
            
            print(f"\n📈 Metrics Update {i+1}:")
            print(f"  CPU: {system.cpu_percent:.1f}% | Memory: {system.memory_percent:.1f}%")
            print(f"  Requests/sec: {network.requests_per_second:.1f}")
            print(f"  Avg Response Time: {network.average_response_time:.3f}s")
            print(f"  P95 Response Time: {network.p95_response_time:.3f}s")
            print(f"  Active Connections: {network.active_connections}")
            
            # Check alerts
            alerts = await accelerator.monitor.get_alerts()
            if alerts:
                print("  ⚠️  Alerts:")
                for alert in alerts:
                    print(f"    - {alert['message']}")
            
            await asyncio.sleep(1)
        
        # Wait for requests to complete
        await request_task
        
        # Final statistics
        print("\n📋 Final Performance Report:")
        stats = await accelerator.get_stats()
        print(f"  Total Requests: {stats.total_requests}")
        print(f"  Success Rate: {stats.successful_requests/stats.total_requests*100:.1f}%")
        print(f"  Average Response Time: {stats.average_response_time:.3f}s")


async def concurrent_requests_example():
    """Concurrent requests example"""
    print("\n🔄 Concurrent Requests Example")
    print("=" * 40)
    
    config = AcceleratorConfig(
        max_connections=200,
        enable_compression=True,
        enable_prometheus=False
    )
    
    async with NetworkAccelerator(config) as accelerator:
        # Test URLs
        urls = [
            "https://httpbin.org/get",
            "https://httpbin.org/post",
            "https://httpbin.org/status/200",
            "https://httpbin.org/status/201",
            "https://httpbin.org/status/202"
        ] * 20  # 100 total requests
        
        print(f"🚀 Making {len(urls)} concurrent requests...")
        
        start_time = time.time()
        
        # Create all request tasks
        tasks = []
        for url in urls:
            task = accelerator.accelerate_request("GET", url)
            tasks.append(task)
        
        # Execute all requests concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Analyze results
        successful = sum(1 for r in results if not isinstance(r, Exception))
        failed = len(results) - successful
        
        print(f"✅ Completed {len(urls)} requests in {total_time:.2f}s")
        print(f"  Successful: {successful}")
        print(f"  Failed: {failed}")
        print(f"  Requests/sec: {len(urls)/total_time:.1f}")
        
        # Connection pool stats
        pool_stats = await accelerator.connection_pool.get_stats()
        print(f"  Max Connections Used: {pool_stats.total_connections}")


async def custom_routing_example():
    """Custom routing example"""
    print("\n🎯 Custom Routing Example")
    print("=" * 40)
    
    config = AcceleratorConfig(
        routing_strategy=RoutingStrategy.RESPONSE_TIME,
        enable_prometheus=False
    )
    
    async with NetworkAccelerator(config) as accelerator:
        # Configure routes for different response time strategies
        accelerator.add_route(
            ".*fast\\.example\\.com.*",
            ["fast-server1:8080", "fast-server2:8080"],
            strategy=RoutingStrategy.LEAST_CONNECTIONS
        )
        
        accelerator.add_route(
            ".*slow\\.example\\.com.*",
            ["slow-server1:8080", "slow-server2:8080"],
            strategy=RoutingStrategy.ROUND_ROBIN
        )
        
        accelerator.add_route(
            ".*critical\\.example\\.com.*",
            ["critical-server1:8080", "critical-server2:8080", "critical-server3:8080"],
            strategy=RoutingStrategy.HEALTH_BASED
        )
        
        print("✅ Custom routing configured")
        
        # Test different routing strategies
        test_urls = [
            "https://fast.example.com/api",
            "https://slow.example.com/api",
            "https://critical.example.com/api"
        ]
        
        for url in test_urls:
            try:
                route = await accelerator.router.get_optimal_route(url)
                print(f"  {url} -> {route}")
            except Exception as e:
                print(f"  ❌ Error routing {url}: {e}")


async def main():
    """Main advanced example function"""
    logging.basicConfig(level=logging.INFO)
    
    try:
        await load_balancing_example()
        await performance_monitoring_example()
        await concurrent_requests_example()
        await custom_routing_example()
        
        print("\n🎉 All advanced examples completed successfully!")
        
    except Exception as e:
        print(f"❌ Advanced example failed: {e}")
        raise


if __name__ == '__main__':
    asyncio.run(main())
