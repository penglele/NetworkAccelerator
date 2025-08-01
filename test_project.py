#!/usr/bin/env python3
"""
Simple test script to verify Network Accelerator project
"""

import sys
import os
import asyncio

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    
    try:
        from network_accelerator import NetworkAccelerator
        print("✅ NetworkAccelerator imported successfully")
    except Exception as e:
        print(f"❌ Failed to import NetworkAccelerator: {e}")
        return False
    
    try:
        from network_accelerator.config.settings import AcceleratorConfig
        print("✅ AcceleratorConfig imported successfully")
    except Exception as e:
        print(f"❌ Failed to import AcceleratorConfig: {e}")
        return False
    
    try:
        from network_accelerator.core.router import RoutingStrategy
        print("✅ RoutingStrategy imported successfully")
    except Exception as e:
        print(f"❌ Failed to import RoutingStrategy: {e}")
        return False
    
    try:
        from network_accelerator.utils.compression import CompressionEngine
        print("✅ CompressionEngine imported successfully")
    except Exception as e:
        print(f"❌ Failed to import CompressionEngine: {e}")
        return False
    
    try:
        from network_accelerator.utils.encryption import EncryptionEngine
        print("✅ EncryptionEngine imported successfully")
    except Exception as e:
        print(f"❌ Failed to import EncryptionEngine: {e}")
        return False
    
    return True

def test_configuration():
    """Test configuration creation"""
    print("\nTesting configuration...")
    
    try:
        from network_accelerator.config.settings import AcceleratorConfig
        from network_accelerator.core.router import RoutingStrategy
        from network_accelerator.utils.compression import CompressionAlgorithm
        from network_accelerator.utils.encryption import EncryptionLevel
        
        config = AcceleratorConfig(
            max_connections=100,
            routing_strategy=RoutingStrategy.HEALTH_BASED,
            enable_compression=True,
            compression_algorithm=CompressionAlgorithm.GZIP,
            enable_encryption=False
        )
        
        print("✅ Configuration created successfully")
        print(f"   Max connections: {config.max_connections}")
        print(f"   Routing strategy: {config.routing_strategy.value}")
        print(f"   Compression enabled: {config.enable_compression}")
        
        return True
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

async def test_compression():
    """Test compression functionality"""
    print("\nTesting compression...")
    
    try:
        from network_accelerator.utils.compression import CompressionEngine, CompressionAlgorithm
        
        engine = CompressionEngine(CompressionAlgorithm.GZIP)
        
        # Test data
        test_data = b"Hello, World! " * 100  # Repetitive data for good compression
        
        # Test compression
        compressed = await engine.compress(test_data)
        print(f"✅ Compression successful")
        print(f"   Original size: {len(test_data)} bytes")
        print(f"   Compressed size: {len(compressed)} bytes")
        print(f"   Compression ratio: {len(compressed)/len(test_data):.2%}")
        
        return True
    except Exception as e:
        print(f"❌ Compression test failed: {e}")
        return False

async def test_encryption():
    """Test encryption functionality"""
    print("\nTesting encryption...")
    
    try:
        from network_accelerator.utils.encryption import EncryptionEngine, EncryptionLevel
        
        engine = EncryptionEngine(EncryptionLevel.BASIC)
        
        # Test data
        test_data = b"Sensitive data that needs encryption"
        
        # Test encryption
        encrypted = await engine.encrypt(test_data)
        print(f"✅ Encryption successful")
        print(f"   Original data: {test_data}")
        print(f"   Encrypted data: {encrypted[:50]}...")
        
        return True
    except Exception as e:
        print(f"❌ Encryption test failed: {e}")
        return False

async def main():
    """Main test function"""
    print("🚀 Network Accelerator Project Test")
    print("=" * 40)
    
    tests = [
        test_imports,
        test_configuration,
        test_compression,
        test_encryption
    ]
    
    passed = 0
    total = len(tests)
    
    for i, test in enumerate(tests):
        if i < 2:  # First two tests are synchronous
            if test():
                passed += 1
        else:  # Last two tests are asynchronous
            if await test():
                passed += 1
        print()
    
    print("=" * 40)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Project is ready to use.")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
