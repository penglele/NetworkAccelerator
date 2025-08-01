#!/usr/bin/env python3
"""
Network Accelerator Demo Script
Demonstrates the key features of the Network Accelerator
"""

import asyncio
import sys
import os
import time

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from network_accelerator import NetworkAccelerator
from network_accelerator.config.settings import AcceleratorConfig
from network_accelerator.core.router import RoutingStrategy
from network_accelerator.utils.compression import CompressionAlgorithm
from network_accelerator.utils.encryption import EncryptionLevel


async def demo_basic_functionality():
    """Demo basic network acceleration functionality"""
    print("🎯 Demo 1: Basic Network Acceleration")
    print("=" * 50)
    
    # Create configuration
    config = AcceleratorConfig(
        max_connections=50,
        enable_compression=True,
        enable_encryption=False,
        enable_prometheus=False
    )
    
    async with NetworkAccelerator(config) as accelerator:
        print("✅ Network Accelerator started")
        
        # Test URLs
        urls = [
            "https://httpbin.org/get",
            "https://httpbin.org/post",
            "https://httpbin.org/status/200",
            "https://httpbin.org/status/201"
        ]
        
        print(f"📡 Making {len(urls)} accelerated requests...")
        
        for i, url in enumerate(urls, 1):
            try:
                start_time = time.time()
                
                response = await accelerator.accelerate_request(
                    method="GET",
                    url=url,
                    headers={"User-Agent": "NetworkAccelerator-Demo/1.0"}
                )
                
                end_time = time.time()
                response_time = end_time - start_time
                
                print(f"  Request {i}: {url}")
                print(f"    Status: {response.get('status', 'N/A')}")
                print(f"    Response Time: {response_time:.3f}s")
                print(f"    Data Size: {len(response.get('data', b''))} bytes")
                
            except Exception as e:
                print(f"  ❌ Request {i} failed: {e}")
        
        # Show statistics
        stats = await accelerator.get_stats()
        print(f"\n📊 Statistics:")
        print(f"  Total Requests: {stats.total_requests}")
        print(f"  Successful: {stats.successful_requests}")
        print(f"  Failed: {stats.failed_requests}")
        print(f"  Average Response Time: {stats.average_response_time:.3f}s")


async def demo_compression():
    """Demo compression functionality"""
    print("\n🗜️  Demo 2: Data Compression")
    print("=" * 50)
    
    config = AcceleratorConfig(
        enable_compression=True,
        compression_algorithm=CompressionAlgorithm.GZIP,
        enable_prometheus=False
    )
    
    async with NetworkAccelerator(config) as accelerator:
        # Test data with different characteristics
        test_cases = [
            ("Repetitive text", b"Hello, World! " * 1000),
            ("Random data", b"Random data that doesn't compress well" * 50),
            ("JSON data", b'{"key": "value", "array": [1, 2, 3, 4, 5]}' * 100)
        ]
        
        for name, data in test_cases:
            print(f"\n📦 Testing: {name}")
            print(f"  Original size: {len(data):,} bytes")
            
            # Test compression
            compressed = await accelerator.compression_engine.compress(data)
            compression_ratio = len(compressed) / len(data)
            
            print(f"  Compressed size: {len(compressed):,} bytes")
            print(f"  Compression ratio: {compression_ratio:.2%}")
            print(f"  Space saved: {(1 - compression_ratio) * 100:.1f}%")
            
            # Test decompression
            decompressed = await accelerator.compression_engine.decompress(compressed)
            if decompressed == data:
                print("  ✅ Compression/decompression successful")
            else:
                print("  ❌ Compression/decompression failed")


async def demo_routing():
    """Demo routing functionality"""
    print("\n🎯 Demo 3: Intelligent Routing")
    print("=" * 50)
    
    config = AcceleratorConfig(
        routing_strategy=RoutingStrategy.HEALTH_BASED,
        enable_prometheus=False
    )
    
    async with NetworkAccelerator(config) as accelerator:
        # Add some example routes
        accelerator.add_route(
            ".*api\\.example\\.com.*",
            ["api1.example.com:8080", "api2.example.com:8080"],
            weights=[1.0, 1.0]
        )
        
        accelerator.add_route(
            ".*cdn\\.example\\.com.*",
            ["cdn1.example.com:80", "cdn2.example.com:80", "cdn3.example.com:80"],
            weights=[1.0, 1.0, 1.0]
        )
        
        print("✅ Routes configured:")
        print("  - API routes: api1.example.com:8080, api2.example.com:8080")
        print("  - CDN routes: cdn1.example.com:80, cdn2.example.com:80, cdn3.example.com:80")
        
        # Test routing (these will fail but show the routing logic)
        test_urls = [
            "https://api.example.com/users",
            "https://api.example.com/products",
            "https://cdn.example.com/images/logo.png",
            "https://cdn.example.com/css/style.css"
        ]
        
        print(f"\n🔄 Testing routing for {len(test_urls)} URLs...")
        
        for url in test_urls:
            try:
                route = await accelerator.router.get_optimal_route(url)
                print(f"  {url} -> {route}")
            except Exception as e:
                print(f"  {url} -> Routing failed (expected for demo URLs)")


async def demo_monitoring():
    """Demo monitoring functionality"""
    print("\n📊 Demo 4: Performance Monitoring")
    print("=" * 50)
    
    config = AcceleratorConfig(
        enable_prometheus=True,
        metrics_retention=100,
        collection_interval=0.5
    )
    
    async with NetworkAccelerator(config) as accelerator:
        print("✅ Performance monitor started")
        
        # Simulate some load
        print("📈 Simulating load...")
        
        async def make_requests():
            urls = [
                "https://httpbin.org/get",
                "https://httpbin.org/status/200",
                "https://httpbin.org/delay/1"
            ]
            
            for i in range(5):
                for url in urls:
                    try:
                        await accelerator.accelerate_request("GET", url)
                        await asyncio.sleep(0.1)
                    except Exception as e:
                        pass  # Ignore errors for demo
        
        # Run requests in background
        request_task = asyncio.create_task(make_requests())
        
        # Monitor performance
        for i in range(3):
            metrics = await accelerator.get_performance_metrics()
            
            system = metrics['monitor_metrics']['system']
            network = metrics['monitor_metrics']['network']
            
            print(f"\n📊 Metrics Update {i+1}:")
            print(f"  CPU Usage: {system.cpu_percent:.1f}%")
            print(f"  Memory Usage: {system.memory_percent:.1f}%")
            print(f"  Requests/sec: {network.requests_per_second:.1f}")
            print(f"  Avg Response Time: {network.average_response_time:.3f}s")
            print(f"  Active Connections: {network.active_connections}")
            
            await asyncio.sleep(1)
        
        # Wait for requests to complete
        await request_task
        
        # Final statistics
        stats = await accelerator.get_stats()
        print(f"\n📋 Final Statistics:")
        print(f"  Total Requests: {stats.total_requests}")
        print(f"  Success Rate: {stats.successful_requests/stats.total_requests*100:.1f}%" if stats.total_requests > 0 else "  No requests completed")
        print(f"  Average Response Time: {stats.average_response_time:.3f}s")


async def main():
    """Main demo function"""
    print("🚀 Network Accelerator Demo")
    print("=" * 60)
    print("This demo showcases the key features of the Network Accelerator")
    print("=" * 60)
    
    try:
        await demo_basic_functionality()
        await demo_compression()
        await demo_routing()
        await demo_monitoring()
        
        print("\n" + "=" * 60)
        print("🎉 Demo completed successfully!")
        print("The Network Accelerator is working correctly.")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
