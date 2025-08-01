"""
Network Accelerator - High-performance network optimization framework

A comprehensive network acceleration solution providing:
- Multi-protocol support (HTTP/HTTPS, TCP, UDP)
- Intelligent routing and load balancing
- Traffic compression and optimization
- Connection pooling and multiplexing
- Real-time monitoring and analytics
- Configurable security and encryption
"""

__version__ = "1.0.0"
__author__ = "Network Architect"
__email__ = "architect@network.com"

from .core.accelerator import NetworkAccelerator
from .core.connection_pool import ConnectionPool
from .core.router import IntelligentRouter
from .core.monitor import PerformanceMonitor

__all__ = [
    "NetworkAccelerator",
    "ConnectionPool", 
    "IntelligentRouter",
    "PerformanceMonitor",
]
