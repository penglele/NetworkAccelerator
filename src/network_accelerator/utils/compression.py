"""
Data compression utilities for network optimization
"""

import asyncio
import logging
import gzip
import zlib
from typing import Optional, Dict, Any
from enum import Enum


class CompressionAlgorithm(Enum):
    """Supported compression algorithms"""
    GZIP = "gzip"
    DEFLATE = "deflate"
    NONE = "none"


class CompressionEngine:
    """
    High-performance compression engine supporting multiple algorithms
    with automatic algorithm selection based on data characteristics.
    """
    
    def __init__(self, algorithm: CompressionAlgorithm = CompressionAlgorithm.GZIP):
        self.algorithm = algorithm
        self.logger = logging.getLogger(__name__)
        
        # Compression statistics
        self._compression_stats = {
            'total_compressed': 0,
            'total_uncompressed': 0,
            'compression_ratios': [],
            'compression_times': []
        }
        
    async def compress(self, data: bytes) -> bytes:
        """
        Compress data using the configured algorithm
        
        Args:
            data: Raw data to compress
            
        Returns:
            Compressed data
        """
        if not data:
            return data
            
        start_time = asyncio.get_event_loop().time()
        
        try:
            if self.algorithm == CompressionAlgorithm.GZIP:
                compressed = await self._compress_gzip(data)
            elif self.algorithm == CompressionAlgorithm.DEFLATE:
                compressed = await self._compress_deflate(data)
            else:
                return data
                
            # Update statistics
            compression_time = asyncio.get_event_loop().time() - start_time
            self._update_stats(len(data), len(compressed), compression_time)
            
            return compressed
            
        except Exception as e:
            self.logger.error(f"Compression failed: {e}")
            return data
            
    async def decompress(self, data: bytes) -> bytes:
        """
        Decompress data using the configured algorithm
        
        Args:
            data: Compressed data to decompress
            
        Returns:
            Decompressed data
        """
        if not data:
            return data
            
        try:
            if self.algorithm == CompressionAlgorithm.GZIP:
                return await self._decompress_gzip(data)
            elif self.algorithm == CompressionAlgorithm.DEFLATE:
                return await self._decompress_deflate(data)
            else:
                return data
                
        except Exception as e:
            self.logger.error(f"Decompression failed: {e}")
            return data
            
    async def _compress_gzip(self, data: bytes) -> bytes:
        """Compress using gzip"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, gzip.compress, data)
        
    async def _decompress_gzip(self, data: bytes) -> bytes:
        """Decompress using gzip"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, gzip.decompress, data)
        
    async def _compress_deflate(self, data: bytes) -> bytes:
        """Compress using deflate"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, zlib.compress, data)
        
    async def _decompress_deflate(self, data: bytes) -> bytes:
        """Decompress using deflate"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, zlib.decompress, data)
        
    def _update_stats(self, original_size: int, compressed_size: int, compression_time: float) -> None:
        """Update compression statistics"""
        self._compression_stats['total_uncompressed'] += original_size
        self._compression_stats['total_compressed'] += compressed_size
        
        if original_size > 0:
            ratio = compressed_size / original_size
            self._compression_stats['compression_ratios'].append(ratio)
            
            # Keep only last 1000 ratios
            if len(self._compression_stats['compression_ratios']) > 1000:
                self._compression_stats['compression_ratios'].pop(0)
                
        self._compression_stats['compression_times'].append(compression_time)
        
        # Keep only last 1000 times
        if len(self._compression_stats['compression_times']) > 1000:
            self._compression_stats['compression_times'].pop(0)
            
    def get_compression_ratio(self) -> float:
        """Get average compression ratio"""
        if not self._compression_stats['compression_ratios']:
            return 1.0
            
        return sum(self._compression_stats['compression_ratios']) / len(self._compression_stats['compression_ratios'])
        
    def get_compression_stats(self) -> Dict[str, Any]:
        """Get compression statistics"""
        return {
            'algorithm': self.algorithm.value,
            'total_uncompressed': self._compression_stats['total_uncompressed'],
            'total_compressed': self._compression_stats['total_compressed'],
            'average_compression_ratio': self.get_compression_ratio(),
            'average_compression_time': (
                sum(self._compression_stats['compression_times']) / len(self._compression_stats['compression_times'])
                if self._compression_stats['compression_times'] else 0.0
            ),
            'total_compressions': len(self._compression_stats['compression_ratios'])
        }
        
    def should_compress(self, data: bytes, min_size: int = 1024) -> bool:
        """
        Determine if data should be compressed based on size and content
        
        Args:
            data: Data to evaluate
            min_size: Minimum size to consider compression
            
        Returns:
            True if data should be compressed
        """
        if len(data) < min_size:
            return False
            
        # Check if data is already compressed
        if data.startswith(b'\x1f\x8b'):  # gzip
            return False
        if data.startswith(b'\x78\x9c') or data.startswith(b'\x78\xda'):  # deflate
            return False
            
        return True
