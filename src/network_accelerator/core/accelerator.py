"""
Main Network Accelerator class
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from contextlib import asynccontextmanager

from .connection_pool import ConnectionPool
from .router import IntelligentRouter
from .monitor import PerformanceMonitor
from ..utils.compression import CompressionEngine
from ..utils.encryption import EncryptionEngine
from ..config.settings import AcceleratorConfig


@dataclass
class AccelerationStats:
    """Statistics for network acceleration"""
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    average_response_time: float = 0.0
    compression_ratio: float = 0.0
    bandwidth_saved: int = 0
    active_connections: int = 0


class NetworkAccelerator:
    """
    High-performance network accelerator with intelligent routing,
    connection pooling, compression, and monitoring capabilities.
    """
    
    def __init__(self, config: Optional[AcceleratorConfig] = None):
        self.config = config or AcceleratorConfig()
        self.logger = logging.getLogger(__name__)
        
        # Core components
        self.connection_pool = ConnectionPool(
            max_connections=self.config.max_connections,
            connection_timeout=self.config.connection_timeout
        )
        self.router = IntelligentRouter(
            routing_strategy=self.config.routing_strategy,
            health_check_interval=self.config.health_check_interval
        )
        self.monitor = PerformanceMonitor()
        
        # Optimization engines
        self.compression_engine = CompressionEngine(
            algorithm=self.config.compression_algorithm
        )
        self.encryption_engine = EncryptionEngine(
            encryption_level=self.config.encryption_level
        )
        
        # Statistics
        self.stats = AccelerationStats()
        self._running = False
        
    async def start(self) -> None:
        """Start the network accelerator"""
        if self._running:
            self.logger.warning("Network accelerator is already running")
            return
            
        self.logger.info("Starting network accelerator...")
        
        # Initialize components
        await self.connection_pool.initialize()
        await self.router.initialize()
        await self.monitor.start()
        
        self._running = True
        self.logger.info("Network accelerator started successfully")
        
    async def stop(self) -> None:
        """Stop the network accelerator"""
        if not self._running:
            return
            
        self.logger.info("Stopping network accelerator...")
        
        # Cleanup components
        await self.connection_pool.close()
        await self.router.close()
        await self.monitor.stop()
        
        self._running = False
        self.logger.info("Network accelerator stopped")
        
    async def __aenter__(self):
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.stop()
    
    @asynccontextmanager
    async def session(self):
        """Context manager for accelerator session"""
        await self.start()
        try:
            yield self
        finally:
            await self.stop()
            
    async def accelerate_request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        data: Optional[bytes] = None,
        timeout: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Accelerate a network request with intelligent routing and optimization
        
        Args:
            method: HTTP method (GET, POST, etc.)
            url: Target URL
            headers: Request headers
            data: Request data
            timeout: Request timeout
            
        Returns:
            Response dictionary with status, headers, and data
        """
        if not self._running:
            raise RuntimeError("Network accelerator is not running")
            
        start_time = asyncio.get_event_loop().time()
        
        try:
            # Get optimal route
            route = await self.router.get_optimal_route(url)
            
            # Get connection from pool
            async with self.connection_pool.get_connection(route) as conn:
                # Compress data if enabled
                if self.config.enable_compression and data:
                    data = await self.compression_engine.compress(data)
                    
                # Encrypt data if enabled
                if self.config.enable_encryption and data:
                    data = await self.encryption_engine.encrypt(data)
                    
                # Execute request
                response = await conn.request(
                    method=method,
                    url=url,
                    headers=headers,
                    data=data,
                    timeout=timeout or self.config.request_timeout
                )
                
                # Decompress response if needed
                if self.config.enable_compression and response.get('data'):
                    response['data'] = await self.compression_engine.decompress(
                        response['data']
                    )
                    
                # Decrypt response if needed
                if self.config.enable_encryption and response.get('data'):
                    response['data'] = await self.encryption_engine.decrypt(
                        response['data']
                    )
                    
                # Update statistics
                self._update_stats(response, start_time)
                
                return response
                
        except Exception as e:
            self.logger.error(f"Request acceleration failed: {e}")
            self.stats.failed_requests += 1
            raise
            
    def _update_stats(self, response: Dict[str, Any], start_time: float) -> None:
        """Update acceleration statistics"""
        self.stats.total_requests += 1
        
        if response.get('status', 0) < 400:
            self.stats.successful_requests += 1
        else:
            self.stats.failed_requests += 1
            
        response_time = asyncio.get_event_loop().time() - start_time
        self.stats.average_response_time = (
            (self.stats.average_response_time * (self.stats.total_requests - 1) + response_time) /
            self.stats.total_requests
        )
        
        self.stats.active_connections = self.connection_pool.active_connections
        
    async def get_stats(self) -> AccelerationStats:
        """Get current acceleration statistics"""
        return self.stats
        
    async def get_performance_metrics(self) -> Dict[str, Any]:
        """Get detailed performance metrics"""
        return {
            'accelerator_stats': self.stats,
            'connection_pool_stats': await self.connection_pool.get_stats(),
            'router_stats': await self.router.get_stats(),
            'monitor_metrics': await self.monitor.get_metrics(),
        }
        
    def add_route(self, pattern: str, target: str, weight: float = 1.0) -> None:
        """Add a new routing rule"""
        self.router.add_route(pattern, target, weight)
        
    def remove_route(self, pattern: str) -> None:
        """Remove a routing rule"""
        self.router.remove_route(pattern)
