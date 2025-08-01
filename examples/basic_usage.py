"""
Basic usage example for Network Accelerator
"""

import asyncio
import logging
from network_accelerator import NetworkAccelerator
from network_accelerator.config.settings import AcceleratorConfig
from network_accelerator.core.router import RoutingStrategy
from network_accelerator.utils.compression import CompressionAlgorithm
from network_accelerator.utils.encryption import EncryptionLevel


async def basic_example():
    """Basic usage example"""
    print("🚀 Network Accelerator - Basic Usage Example")
    print("=" * 50)
    
    # Create configuration
    config = AcceleratorConfig(
        max_connections=50,
        connection_timeout=30.0,
        routing_strategy=RoutingStrategy.HEALTH_BASED,
        enable_compression=True,
        compression_algorithm=CompressionAlgorithm.GZIP,
        enable_encryption=False,
        enable_prometheus=True
    )
    
    # Create and start accelerator
    async with NetworkAccelerator(config) as accelerator:
        print("✅ Network Accelerator started successfully")
        
        # Add some routes
        accelerator.add_route(
            ".*api\\.example\\.com.*",
            ["api1.example.com:8080", "api2.example.com:8080"],
            weights=[1.0, 1.0]
        )
        
        accelerator.add_route(
            ".*static\\.example\\.com.*",
            ["cdn1.example.com:80", "cdn2.example.com:80", "cdn3.example.com:80"],
            weights=[1.0, 1.0, 1.0]
        )
        
        print("✅ Routes configured")
        
        # Make some requests
        urls = [
            "https://httpbin.org/get",
            "https://httpbin.org/post",
            "https://httpbin.org/status/200",
            "https://httpbin.org/status/404"
        ]
        
        print("\n📡 Making accelerated requests...")
        
        for i, url in enumerate(urls, 1):
            try:
                print(f"\nRequest {i}: {url}")
                
                start_time = asyncio.get_event_loop().time()
                
                response = await accelerator.accelerate_request(
                    method="GET",
                    url=url,
                    headers={"User-Agent": "NetworkAccelerator/1.0"}
                )
                
                end_time = asyncio.get_event_loop().time()
                response_time = end_time - start_time
                
                print(f"  Status: {response.get('status', 'N/A')}")
                print(f"  Response Time: {response_time:.3f}s")
                print(f"  Data Size: {len(response.get('data', b''))} bytes")
                
            except Exception as e:
                print(f"  ❌ Error: {e}")
        
        # Get statistics
        print("\n📊 Performance Statistics:")
        stats = await accelerator.get_stats()
        print(f"  Total Requests: {stats.total_requests}")
        print(f"  Successful: {stats.successful_requests}")
        print(f"  Failed: {stats.failed_requests}")
        print(f"  Average Response Time: {stats.average_response_time:.3f}s")
        print(f"  Active Connections: {stats.active_connections}")
        
        # Get detailed metrics
        print("\n📈 Detailed Metrics:")
        metrics = await accelerator.get_performance_metrics()
        
        system_metrics = metrics['monitor_metrics']['system']
        print(f"  CPU Usage: {system_metrics.cpu_percent:.1f}%")
        print(f"  Memory Usage: {system_metrics.memory_percent:.1f}%")
        print(f"  Network Sent: {system_metrics.network_bytes_sent:,} bytes")
        print(f"  Network Received: {system_metrics.network_bytes_recv:,} bytes")
        
        # Check for alerts
        alerts = await accelerator.monitor.get_alerts()
        if alerts:
            print("\n⚠️  Active Alerts:")
            for alert in alerts:
                print(f"  - {alert['severity'].upper()}: {alert['message']}")
        else:
            print("\n✅ No active alerts")
        
        print("\n✅ Example completed successfully!")


async def compression_example():
    """Compression example"""
    print("\n🗜️  Compression Example")
    print("=" * 30)
    
    config = AcceleratorConfig(
        enable_compression=True,
        compression_algorithm=CompressionAlgorithm.GZIP,
        enable_prometheus=False
    )
    
    async with NetworkAccelerator(config) as accelerator:
        # Test compression
        test_data = b"Hello, World! " * 1000  # Large repetitive data
        
        print(f"Original data size: {len(test_data)} bytes")
        
        compressed = await accelerator.compression_engine.compress(test_data)
        print(f"Compressed size: {len(compressed)} bytes")
        
        compression_ratio = len(compressed) / len(test_data)
        print(f"Compression ratio: {compression_ratio:.2%}")
        
        # Test decompression
        decompressed = await accelerator.compression_engine.decompress(compressed)
        assert decompressed == test_data
        print("✅ Compression/decompression successful")


async def encryption_example():
    """Encryption example"""
    print("\n🔐 Encryption Example")
    print("=" * 30)
    
    config = AcceleratorConfig(
        enable_encryption=True,
        encryption_level=EncryptionLevel.BASIC,
        enable_prometheus=False
    )
    
    async with NetworkAccelerator(config) as accelerator:
        # Test encryption
        test_data = b"Sensitive data that needs encryption"
        
        print(f"Original data: {test_data}")
        
        encrypted = await accelerator.encryption_engine.encrypt(test_data)
        print(f"Encrypted data: {encrypted[:50]}...")
        
        # Test decryption
        decrypted = await accelerator.encryption_engine.decrypt(encrypted)
        print(f"Decrypted data: {decrypted}")
        
        assert decrypted == test_data
        print("✅ Encryption/decryption successful")


async def main():
    """Main example function"""
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    try:
        await basic_example()
        await compression_example()
        await encryption_example()
        
    except Exception as e:
        print(f"❌ Example failed: {e}")
        raise


if __name__ == '__main__':
    asyncio.run(main())
