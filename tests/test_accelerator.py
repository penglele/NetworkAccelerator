"""
Tests for network accelerator core functionality
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock

from network_accelerator.core.accelerator import NetworkAccelerator, AccelerationStats
from network_accelerator.config.settings import AcceleratorConfig
from network_accelerator.core.router import RoutingStrategy
from network_accelerator.utils.compression import CompressionAlgorithm
from network_accelerator.utils.encryption import EncryptionLevel


@pytest.fixture
def config():
    """Test configuration"""
    return AcceleratorConfig(
        max_connections=10,
        connection_timeout=5.0,
        routing_strategy=RoutingStrategy.ROUND_ROBIN,
        enable_compression=False,
        enable_encryption=False,
        enable_prometheus=False
    )


@pytest.fixture
async def accelerator(config):
    """Test accelerator instance"""
    acc = NetworkAccelerator(config)
    await acc.start()
    yield acc
    await acc.stop()


@pytest.mark.asyncio
async def test_accelerator_initialization(config):
    """Test accelerator initialization"""
    accelerator = NetworkAccelerator(config)
    
    assert accelerator.config == config
    assert accelerator.stats.total_requests == 0
    assert not accelerator._running


@pytest.mark.asyncio
async def test_accelerator_start_stop(config):
    """Test accelerator start and stop"""
    accelerator = NetworkAccelerator(config)
    
    # Start
    await accelerator.start()
    assert accelerator._running
    
    # Stop
    await accelerator.stop()
    assert not accelerator._running


@pytest.mark.asyncio
async def test_accelerator_session_context():
    """Test accelerator session context manager"""
    config = AcceleratorConfig(enable_prometheus=False)
    
    async with NetworkAccelerator(config) as accelerator:
        assert accelerator._running
        assert isinstance(accelerator.stats, AccelerationStats)


@pytest.mark.asyncio
async def test_accelerator_stats():
    """Test accelerator statistics"""
    config = AcceleratorConfig(enable_prometheus=False)
    
    async with NetworkAccelerator(config) as accelerator:
        stats = await accelerator.get_stats()
        
        assert isinstance(stats, AccelerationStats)
        assert stats.total_requests == 0
        assert stats.successful_requests == 0
        assert stats.failed_requests == 0


@pytest.mark.asyncio
async def test_accelerator_performance_metrics(config):
    """Test performance metrics collection"""
    async with NetworkAccelerator(config) as accelerator:
        metrics = await accelerator.get_performance_metrics()
        
        assert 'accelerator_stats' in metrics
        assert 'connection_pool_stats' in metrics
        assert 'router_stats' in metrics
        assert 'monitor_metrics' in metrics


@pytest.mark.asyncio
async def test_accelerator_route_management(config):
    """Test route management"""
    async with NetworkAccelerator(config) as accelerator:
        # Add route
        accelerator.add_route(".*example\\.com.*", ["server1:8080", "server2:8080"])
        
        # Remove route
        accelerator.remove_route(".*example\\.com.*")


@pytest.mark.asyncio
async def test_accelerator_compression():
    """Test compression functionality"""
    config = AcceleratorConfig(
        enable_compression=True,
        compression_algorithm=CompressionAlgorithm.GZIP,
        enable_prometheus=False
    )
    
    async with NetworkAccelerator(config) as accelerator:
        # Test compression engine
        compression_engine = accelerator.compression_engine
        assert compression_engine.algorithm == CompressionAlgorithm.GZIP
        
        # Test compression
        test_data = b"Hello, World! " * 100  # Repeat to make it compressible
        compressed = await compression_engine.compress(test_data)
        assert len(compressed) < len(test_data)
        
        # Test decompression
        decompressed = await compression_engine.decompress(compressed)
        assert decompressed == test_data


@pytest.mark.asyncio
async def test_accelerator_encryption():
    """Test encryption functionality"""
    config = AcceleratorConfig(
        enable_encryption=True,
        encryption_level=EncryptionLevel.BASIC,
        enable_prometheus=False
    )
    
    async with NetworkAccelerator(config) as accelerator:
        # Test encryption engine
        encryption_engine = accelerator.encryption_engine
        assert encryption_engine.encryption_level == EncryptionLevel.BASIC
        
        # Test encryption
        test_data = b"Hello, World!"
        encrypted = await encryption_engine.encrypt(test_data)
        assert encrypted != test_data
        
        # Test decryption
        decrypted = await encryption_engine.decrypt(encrypted)
        assert decrypted == test_data


@pytest.mark.asyncio
async def test_accelerator_error_handling(config):
    """Test error handling"""
    async with NetworkAccelerator(config) as accelerator:
        # Test with invalid URL
        with pytest.raises(ValueError):
            await accelerator.accelerate_request("GET", "invalid-url")


if __name__ == '__main__':
    pytest.main([__file__])
