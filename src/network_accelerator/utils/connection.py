"""
Connection management utilities
"""

import asyncio
import logging
import time
from typing import Dict, Any, Optional
import aiohttp
from dataclasses import dataclass


@dataclass
class ConnectionState:
    """Connection state information"""
    is_available: bool = True
    is_stale: bool = False
    last_used: float = 0.0
    created_at: float = 0.0
    request_count: int = 0
    error_count: int = 0


class Connection:
    """
    High-performance connection wrapper with connection pooling,
    keep-alive, and automatic retry capabilities.
    """
    
    def __init__(
        self,
        url: str,
        timeout: float = 30.0,
        keepalive_timeout: float = 60.0,
        max_retries: int = 3
    ):
        self.url = url
        self.timeout = timeout
        self.keepalive_timeout = keepalive_timeout
        self.max_retries = max_retries
        
        self.logger = logging.getLogger(__name__)
        self.state = ConnectionState()
        self._session: Optional[aiohttp.ClientSession] = None
        self._connector: Optional[aiohttp.TCPConnector] = None
        
    async def initialize(self) -> None:
        """Initialize the connection"""
        self.state.created_at = time.time()
        
        # Create connector with keep-alive
        self._connector = aiohttp.TCPConnector(
            keepalive_timeout=self.keepalive_timeout,
            limit=1,  # One connection per instance
            limit_per_host=1
        )
        
        # Create session
        timeout_config = aiohttp.ClientTimeout(total=self.timeout)
        self._session = aiohttp.ClientSession(
            connector=self._connector,
            timeout=timeout_config
        )
        
        self.logger.debug(f"Connection initialized for {self.url}")
        
    async def close(self) -> None:
        """Close the connection"""
        if self._session:
            await self._session.close()
            self._session = None
            
        if self._connector:
            await self._connector.close()
            self._connector = None
            
        self.logger.debug(f"Connection closed for {self.url}")
        
    def is_available(self) -> bool:
        """Check if connection is available for use"""
        if not self._session:
            return False
            
        # Check if connection is stale
        if time.time() - self.state.last_used > self.keepalive_timeout:
            self.state.is_stale = True
            return False
            
        return self.state.is_available and not self.state.is_stale
        
    def is_stale(self) -> bool:
        """Check if connection is stale"""
        return self.state.is_stale
        
    def mark_in_use(self) -> None:
        """Mark connection as in use"""
        self.state.is_available = False
        self.state.last_used = time.time()
        
    def mark_available(self) -> None:
        """Mark connection as available"""
        self.state.is_available = True
        
    async def request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        data: Optional[bytes] = None,
        timeout: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Execute a request through this connection
        
        Args:
            method: HTTP method
            url: Target URL
            headers: Request headers
            data: Request data
            timeout: Request timeout
            
        Returns:
            Response dictionary
        """
        if not self._session:
            raise RuntimeError("Connection not initialized")
            
        self.state.request_count += 1
        start_time = time.time()
        
        # Retry logic
        for attempt in range(self.max_retries):
            try:
                response = await self._execute_request(
                    method, url, headers, data, timeout
                )
                
                # Update last used time
                self.state.last_used = time.time()
                return response
                
            except Exception as e:
                self.state.error_count += 1
                self.logger.warning(
                    f"Request attempt {attempt + 1} failed for {url}: {e}"
                )
                
                if attempt == self.max_retries - 1:
                    raise
                    
                # Wait before retry
                await asyncio.sleep(0.1 * (attempt + 1))
                
    async def _execute_request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        data: Optional[bytes] = None,
        timeout: Optional[float] = None
    ) -> Dict[str, Any]:
        """Execute a single request attempt"""
        # Use connection URL if relative URL provided
        if not url.startswith(('http://', 'https://')):
            url = f"{self.url.rstrip('/')}/{url.lstrip('/')}"
            
        # Prepare request data
        request_kwargs = {
            'method': method,
            'url': url,
            'headers': headers or {},
        }
        
        if data:
            request_kwargs['data'] = data
            
        # Execute request
        async with self._session.request(**request_kwargs) as response:
            response_data = await response.read()
            
            return {
                'status': response.status,
                'headers': dict(response.headers),
                'data': response_data,
                'url': str(response.url),
                'method': method
            }
            
    def get_stats(self) -> Dict[str, Any]:
        """Get connection statistics"""
        return {
            'url': self.url,
            'state': self.state,
            'is_available': self.is_available(),
            'is_stale': self.is_stale(),
            'age': time.time() - self.state.created_at,
            'idle_time': time.time() - self.state.last_used
        }
