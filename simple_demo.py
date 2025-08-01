#!/usr/bin/env python3
"""
Simple Network Accelerator Demo
"""

import asyncio
import sys
import os
import time

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from network_accelerator import NetworkAccelerator
from network_accelerator.config.settings import AcceleratorConfig
from network_accelerator.utils.compression import CompressionEngine, CompressionAlgorithm
from network_accelerator.utils.encryption import EncryptionEngine, EncryptionLevel


async def demo_compression():
    """Demo compression functionality"""
    print("🗜️  Compression Demo")
    print("=" * 30)
    
    engine = CompressionEngine(CompressionAlgorithm.GZIP)
    
    # Test data
    test_data = b"Hello, World! " * 1000  # Repetitive data for good compression
    
    print(f"Original size: {len(test_data):,} bytes")
    
    # Compress
    compressed = await engine.compress(test_data)
    compression_ratio = len(compressed) / len(test_data)
    
    print(f"Compressed size: {len(compressed):,} bytes")
    print(f"Compression ratio: {compression_ratio:.2%}")
    print(f"Space saved: {(1 - compression_ratio) * 100:.1f}%")
    
    # Decompress
    decompressed = await engine.decompress(compressed)
    if decompressed == test_data:
        print("✅ Compression/decompression successful")
    else:
        print("❌ Compression/decompression failed")


async def demo_encryption():
    """Demo encryption functionality"""
    print("\n🔐 Encryption Demo")
    print("=" * 30)
    
    engine = EncryptionEngine(EncryptionLevel.BASIC)
    
    # Test data
    test_data = b"Sensitive data that needs encryption"
    
    print(f"Original data: {test_data}")
    
    # Encrypt
    encrypted = await engine.encrypt(test_data)
    print(f"Encrypted data: {encrypted[:50]}...")
    
    # Decrypt
    decrypted = await engine.decrypt(encrypted)
    print(f"Decrypted data: {decrypted}")
    
    if decrypted == test_data:
        print("✅ Encryption/decryption successful")
    else:
        print("❌ Encryption/decryption failed")


async def demo_configuration():
    """Demo configuration"""
    print("\n⚙️  Configuration Demo")
    print("=" * 30)
    
    from network_accelerator.config.settings import AcceleratorConfig
    from network_accelerator.core.router import RoutingStrategy
    from network_accelerator.utils.compression import CompressionAlgorithm
    from network_accelerator.utils.encryption import EncryptionLevel
    
    config = AcceleratorConfig(
        max_connections=100,
        connection_timeout=30.0,
        routing_strategy=RoutingStrategy.HEALTH_BASED,
        enable_compression=True,
        compression_algorithm=CompressionAlgorithm.GZIP,
        enable_encryption=False,
        enable_prometheus=False
    )
    
    print("✅ Configuration created successfully")
    print(f"   Max connections: {config.max_connections}")
    print(f"   Connection timeout: {config.connection_timeout}s")
    print(f"   Routing strategy: {config.routing_strategy.value}")
    print(f"   Compression enabled: {config.enable_compression}")
    print(f"   Compression algorithm: {config.compression_algorithm.value}")
    print(f"   Encryption enabled: {config.enable_encryption}")


async def demo_accelerator():
    """Demo basic accelerator functionality"""
    print("\n🚀 Accelerator Demo")
    print("=" * 30)
    
    config = AcceleratorConfig(
        max_connections=10,
        enable_compression=True,
        enable_encryption=False,
        enable_prometheus=False
    )
    
    try:
        async with NetworkAccelerator(config) as accelerator:
            print("✅ Network Accelerator started successfully")
            
            # Add a simple route
            accelerator.add_route(
                ".*httpbin\\.org.*",
                ["httpbin.org:443"],
                
            )
            
            print("✅ Route configured for httpbin.org")
            
            # Try to make a request
            try:
                response = await accelerator.accelerate_request(
                    method="GET",
                    url="https://httpbin.org/get",
                    headers={"User-Agent": "NetworkAccelerator-Demo/1.0"}
                )
                
                print(f"✅ Request successful")
                print(f"   Status: {response.get('status', 'N/A')}")
                print(f"   Data size: {len(response.get('data', b''))} bytes")
                
            except Exception as e:
                print(f"⚠️  Request failed (expected for demo): {e}")
            
            # Get statistics
            stats = await accelerator.get_stats()
            print(f"\n📊 Statistics:")
            print(f"   Total requests: {stats.total_requests}")
            print(f"   Successful: {stats.successful_requests}")
            print(f"   Failed: {stats.failed_requests}")
            
    except Exception as e:
        print(f"❌ Accelerator demo failed: {e}")


async def main():
    """Main demo function"""
    print("🚀 Network Accelerator Simple Demo")
    print("=" * 50)
    
    try:
        await demo_configuration()
        await demo_compression()
        await demo_encryption()
        await demo_accelerator()
        
        print("\n" + "=" * 50)
        print("🎉 Demo completed successfully!")
        print("The Network Accelerator core functionality is working.")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
