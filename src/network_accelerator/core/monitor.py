"""
Performance monitoring and metrics collection
"""

import asyncio
import logging
import time
import psutil
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from collections import deque
import statistics

from prometheus_client import Counter, Histogram, Gauge, generate_latest


@dataclass
class SystemMetrics:
    """System performance metrics"""
    cpu_percent: float = 0.0
    memory_percent: float = 0.0
    network_bytes_sent: int = 0
    network_bytes_recv: int = 0
    disk_io_read: int = 0
    disk_io_write: int = 0


@dataclass
class NetworkMetrics:
    """Network performance metrics"""
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    average_response_time: float = 0.0
    p95_response_time: float = 0.0
    p99_response_time: float = 0.0
    requests_per_second: float = 0.0
    bandwidth_utilization: float = 0.0
    compression_ratio: float = 0.0
    active_connections: int = 0


class PerformanceMonitor:
    """
    Comprehensive performance monitoring system with real-time metrics,
    alerting, and Prometheus integration.
    """
    
    def __init__(
        self,
        metrics_retention: int = 1000,
        collection_interval: float = 1.0,
        enable_prometheus: bool = True
    ):
        self.metrics_retention = metrics_retention
        self.collection_interval = collection_interval
        self.enable_prometheus = enable_prometheus
        
        self.logger = logging.getLogger(__name__)
        self._running = False
        self._collection_task: Optional[asyncio.Task] = None
        
        # Metrics storage
        self._system_metrics: deque = deque(maxlen=metrics_retention)
        self._network_metrics: deque = deque(maxlen=metrics_retention)
        self._response_times: deque = deque(maxlen=metrics_retention)
        
        # Current metrics
        self._current_system = SystemMetrics()
        self._current_network = NetworkMetrics()
        
        # Prometheus metrics
        if enable_prometheus:
            self._setup_prometheus_metrics()
            
        # Performance counters
        self._request_counter = 0
        self._success_counter = 0
        self._failure_counter = 0
        self._last_collection_time = time.time()
        
    def _setup_prometheus_metrics(self) -> None:
        """Setup Prometheus metrics"""
        self.request_counter = Counter(
            'network_accelerator_requests_total',
            'Total number of requests',
            ['method', 'status']
        )
        
        self.response_time_histogram = Histogram(
            'network_accelerator_response_time_seconds',
            'Response time in seconds',
            ['method', 'status']
        )
        
        self.active_connections_gauge = Gauge(
            'network_accelerator_active_connections',
            'Number of active connections'
        )
        
        self.cpu_usage_gauge = Gauge(
            'network_accelerator_cpu_usage_percent',
            'CPU usage percentage'
        )
        
        self.memory_usage_gauge = Gauge(
            'network_accelerator_memory_usage_percent',
            'Memory usage percentage'
        )
        
    async def start(self) -> None:
        """Start the performance monitor"""
        if self._running:
            return
            
        self.logger.info("Starting performance monitor...")
        self._running = True
        self._collection_task = asyncio.create_task(self._collection_loop())
        self.logger.info("Performance monitor started")
        
    async def stop(self) -> None:
        """Stop the performance monitor"""
        if not self._running:
            return
            
        self.logger.info("Stopping performance monitor...")
        self._running = False
        
        if self._collection_task:
            self._collection_task.cancel()
            try:
                await self._collection_task
            except asyncio.CancelledError:
                pass
                
        self.logger.info("Performance monitor stopped")
        
    async def _collection_loop(self) -> None:
        """Main metrics collection loop"""
        while self._running:
            try:
                await self._collect_metrics()
                await asyncio.sleep(self.collection_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error in metrics collection: {e}")
                
    async def _collect_metrics(self) -> None:
        """Collect current system and network metrics"""
        # Collect system metrics
        self._current_system = await self._collect_system_metrics()
        self._system_metrics.append(self._current_system)
        
        # Collect network metrics
        self._current_network = await self._collect_network_metrics()
        self._network_metrics.append(self._current_network)
        
        # Update Prometheus metrics
        if self.enable_prometheus:
            self._update_prometheus_metrics()
            
    async def _collect_system_metrics(self) -> SystemMetrics:
        """Collect system performance metrics"""
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            
            # Get network I/O
            net_io = psutil.net_io_counters()
            
            # Get disk I/O
            disk_io = psutil.disk_io_counters()
            
            return SystemMetrics(
                cpu_percent=cpu_percent,
                memory_percent=memory.percent,
                network_bytes_sent=net_io.bytes_sent,
                network_bytes_recv=net_io.bytes_recv,
                disk_io_read=disk_io.read_bytes if disk_io else 0,
                disk_io_write=disk_io.write_bytes if disk_io else 0
            )
        except Exception as e:
            self.logger.error(f"Error collecting system metrics: {e}")
            return SystemMetrics()
            
    async def _collect_network_metrics(self) -> NetworkMetrics:
        """Collect network performance metrics"""
        current_time = time.time()
        time_diff = current_time - self._last_collection_time
        
        # Calculate requests per second
        requests_per_second = self._request_counter / time_diff if time_diff > 0 else 0
        
        # Calculate response time percentiles
        response_times = list(self._response_times)
        p95_response_time = 0.0
        p99_response_time = 0.0
        
        if response_times:
            sorted_times = sorted(response_times)
            p95_idx = int(len(sorted_times) * 0.95)
            p99_idx = int(len(sorted_times) * 0.99)
            
            p95_response_time = sorted_times[p95_idx] if p95_idx < len(sorted_times) else 0.0
            p99_response_time = sorted_times[p99_idx] if p99_idx < len(sorted_times) else 0.0
            
        # Calculate average response time
        average_response_time = (
            statistics.mean(response_times) if response_times else 0.0
        )
        
        # Calculate compression ratio (placeholder)
        compression_ratio = 0.75  # Example value
        
        # Calculate bandwidth utilization (placeholder)
        bandwidth_utilization = 0.0
        if len(self._system_metrics) >= 2:
            prev_metrics = self._system_metrics[-2]
            bytes_sent_diff = self._current_system.network_bytes_sent - prev_metrics.network_bytes_sent
            bytes_recv_diff = self._current_system.network_bytes_recv - prev_metrics.network_bytes_recv
            total_bytes = bytes_sent_diff + bytes_recv_diff
            bandwidth_utilization = total_bytes / time_diff if time_diff > 0 else 0.0
            
        return NetworkMetrics(
            total_requests=self._request_counter,
            successful_requests=self._success_counter,
            failed_requests=self._failure_counter,
            average_response_time=average_response_time,
            p95_response_time=p95_response_time,
            p99_response_time=p99_response_time,
            requests_per_second=requests_per_second,
            bandwidth_utilization=bandwidth_utilization,
            compression_ratio=compression_ratio,
            active_connections=0  # Will be updated by connection pool
        )
        
    def _update_prometheus_metrics(self) -> None:
        """Update Prometheus metrics"""
        try:
            # Update gauges
            self.cpu_usage_gauge.set(self._current_system.cpu_percent)
            self.memory_usage_gauge.set(self._current_system.memory_percent)
            self.active_connections_gauge.set(self._current_network.active_connections)
            
        except Exception as e:
            self.logger.error(f"Error updating Prometheus metrics: {e}")
            
    def record_request(
        self,
        method: str,
        status: int,
        response_time: float,
        success: bool = True
    ) -> None:
        """
        Record a request for metrics collection
        
        Args:
            method: HTTP method
            status: Response status code
            response_time: Response time in seconds
            success: Whether the request was successful
        """
        self._request_counter += 1
        self._response_times.append(response_time)
        
        if success:
            self._success_counter += 1
        else:
            self._failure_counter += 1
            
        # Update Prometheus metrics
        if self.enable_prometheus:
            try:
                self.request_counter.labels(method=method, status=str(status)).inc()
                self.response_time_histogram.labels(method=method, status=str(status)).observe(response_time)
            except Exception as e:
                self.logger.error(f"Error recording Prometheus metrics: {e}")
                
    def update_active_connections(self, count: int) -> None:
        """Update active connections count"""
        self._current_network.active_connections = count
        
    async def get_metrics(self) -> Dict[str, Any]:
        """Get current performance metrics"""
        return {
            'system': self._current_system,
            'network': self._current_network,
            'historical': {
                'system_metrics': list(self._system_metrics),
                'network_metrics': list(self._network_metrics),
                'response_times': list(self._response_times)
            }
        }
        
    def get_prometheus_metrics(self) -> str:
        """Get Prometheus metrics in text format"""
        if not self.enable_prometheus:
            return ""
        return generate_latest()
        
    async def get_alerts(self) -> List[Dict[str, Any]]:
        """Get current performance alerts"""
        alerts = []
        
        # CPU usage alert
        if self._current_system.cpu_percent > 80:
            alerts.append({
                'type': 'high_cpu_usage',
                'severity': 'warning',
                'message': f'CPU usage is high: {self._current_system.cpu_percent:.1f}%',
                'value': self._current_system.cpu_percent,
                'threshold': 80
            })
            
        # Memory usage alert
        if self._current_system.memory_percent > 85:
            alerts.append({
                'type': 'high_memory_usage',
                'severity': 'warning',
                'message': f'Memory usage is high: {self._current_system.memory_percent:.1f}%',
                'value': self._current_system.memory_percent,
                'threshold': 85
            })
            
        # Response time alert
        if self._current_network.p95_response_time > 1.0:
            alerts.append({
                'type': 'high_response_time',
                'severity': 'warning',
                'message': f'P95 response time is high: {self._current_network.p95_response_time:.3f}s',
                'value': self._current_network.p95_response_time,
                'threshold': 1.0
            })
            
        # Error rate alert
        if self._current_network.total_requests > 0:
            error_rate = self._current_network.failed_requests / self._current_network.total_requests
            if error_rate > 0.05:  # 5% error rate
                alerts.append({
                    'type': 'high_error_rate',
                    'severity': 'critical',
                    'message': f'Error rate is high: {error_rate:.2%}',
                    'value': error_rate,
                    'threshold': 0.05
                })
                
        return alerts
