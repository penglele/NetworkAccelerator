"""
Connection pool for managing and reusing network connections
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from contextlib import asynccontextmanager
import aiohttp
import time

from ..utils.connection import Connection


@dataclass
class PoolStats:
    """Connection pool statistics"""
    total_connections: int = 0
    active_connections: int = 0
    idle_connections: int = 0
    connection_errors: int = 0
    average_connection_time: float = 0.0


class ConnectionPool:
    """
    High-performance connection pool with intelligent connection management,
    health checking, and automatic failover capabilities.
    """
    
    def __init__(
        self,
        max_connections: int = 100,
        connection_timeout: float = 30.0,
        keepalive_timeout: float = 60.0,
        max_retries: int = 3
    ):
        self.max_connections = max_connections
        self.connection_timeout = connection_timeout
        self.keepalive_timeout = keepalive_timeout
        self.max_retries = max_retries
        
        self.logger = logging.getLogger(__name__)
        self._connections: Dict[str, List[Connection]] = {}
        self._stats = PoolStats()
        self._lock = asyncio.Lock()
        self._cleanup_task: Optional[asyncio.Task] = None
        
    async def initialize(self) -> None:
        """Initialize the connection pool"""
        self.logger.info("Initializing connection pool...")
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())
        self.logger.info("Connection pool initialized")
        
    async def close(self) -> None:
        """Close all connections in the pool"""
        if self._cleanup_task:
            self._cleanup_task.cancel()
            
        async with self._lock:
            for connections in self._connections.values():
                for conn in connections:
                    await conn.close()
            self._connections.clear()
            
        self.logger.info("Connection pool closed")
        
    @asynccontextmanager
    async def get_connection(self, target: str) -> Connection:
        """
        Get a connection from the pool or create a new one
        
        Args:
            target: Target host:port or URL
            
        Yields:
            Connection object
        """
        connection = await self._acquire_connection(target)
        try:
            yield connection
        finally:
            await self._release_connection(target, connection)
            
    async def _acquire_connection(self, target: str) -> Connection:
        """Acquire a connection from the pool"""
        async with self._lock:
            if target not in self._connections:
                self._connections[target] = []
                
            connections = self._connections[target]
            
            # Try to find an available connection
            for conn in connections:
                if conn.is_available():
                    conn.mark_in_use()
                    self._stats.active_connections += 1
                    return conn
                    
            # Create new connection if pool not full
            if len(connections) < self.max_connections:
                conn = await self._create_connection(target)
                connections.append(conn)
                conn.mark_in_use()
                self._stats.total_connections += 1
                self._stats.active_connections += 1
                return conn
                
            # Wait for a connection to become available
            while True:
                for conn in connections:
                    if conn.is_available():
                        conn.mark_in_use()
                        self._stats.active_connections += 1
                        return conn
                        
                # Wait a bit before checking again
                await asyncio.sleep(0.1)
                
    async def _release_connection(self, target: str, connection: Connection) -> None:
        """Release a connection back to the pool"""
        async with self._lock:
            connection.mark_available()
            self._stats.active_connections -= 1
            self._stats.idle_connections += 1
            
    async def _create_connection(self, target: str) -> Connection:
        """Create a new connection to the target"""
        start_time = time.time()
        
        try:
            # Parse target
            if target.startswith(('http://', 'https://')):
                url = target
            else:
                url = f"http://{target}"
                
            # Create connection
            conn = Connection(
                url=url,
                timeout=self.connection_timeout,
                keepalive_timeout=self.keepalive_timeout
            )
            
            await conn.initialize()
            
            # Update stats
            connection_time = time.time() - start_time
            self._stats.average_connection_time = (
                (self._stats.average_connection_time * (self._stats.total_connections - 1) + connection_time) /
                self._stats.total_connections
            )
            
            return conn
            
        except Exception as e:
            self.logger.error(f"Failed to create connection to {target}: {e}")
            self._stats.connection_errors += 1
            raise
            
    async def _cleanup_loop(self) -> None:
        """Background task to clean up stale connections"""
        while True:
            try:
                await asyncio.sleep(30)  # Check every 30 seconds
                await self._cleanup_stale_connections()
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error in cleanup loop: {e}")
                
    async def _cleanup_stale_connections(self) -> None:
        """Remove stale connections from the pool"""
        async with self._lock:
            for target, connections in self._connections.items():
                # Remove stale connections
                connections[:] = [
                    conn for conn in connections
                    if not conn.is_stale()
                ]
                
                # Update stats
                self._stats.idle_connections = sum(
                    len([c for c in conns if c.is_available()])
                    for conns in self._connections.values()
                )
                
    async def get_stats(self) -> PoolStats:
        """Get connection pool statistics"""
        return self._stats
        
    @property
    def active_connections(self) -> int:
        """Get number of active connections"""
        return self._stats.active_connections
