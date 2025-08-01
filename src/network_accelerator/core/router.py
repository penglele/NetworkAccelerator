"""
Intelligent router for optimal path selection and load balancing
"""

import asyncio
import logging
import re
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import time
import random

from urllib.parse import urlparse


class RoutingStrategy(Enum):
    """Routing strategies"""
    ROUND_ROBIN = "round_robin"
    WEIGHTED_ROUND_ROBIN = "weighted_round_robin"
    LEAST_CONNECTIONS = "least_connections"
    RESPONSE_TIME = "response_time"
    HEALTH_BASED = "health_based"


@dataclass
class Route:
    """Route configuration"""
    pattern: str
    targets: List[str]
    weights: List[float]
    strategy: RoutingStrategy
    health_check_url: Optional[str] = None
    health_check_interval: float = 30.0
    timeout: float = 5.0


@dataclass
class RouterStats:
    """Router statistics"""
    total_routes: int = 0
    total_requests: int = 0
    route_hits: Dict[str, int] = None
    average_response_times: Dict[str, int] = None
    health_checks: int = 0
    failed_health_checks: int = 0


class IntelligentRouter:
    """
    Intelligent router with multiple routing strategies,
    health checking, and automatic failover capabilities.
    """
    
    def __init__(
        self,
        routing_strategy: RoutingStrategy = RoutingStrategy.HEALTH_BASED,
        health_check_interval: float = 30.0,
        default_timeout: float = 5.0
    ):
        self.default_strategy = routing_strategy
        self.health_check_interval = health_check_interval
        self.default_timeout = default_timeout
        
        self.logger = logging.getLogger(__name__)
        self._routes: Dict[str, Route] = {}
        self._stats = RouterStats()
        self._health_status: Dict[str, bool] = {}
        self._response_times: Dict[str, List[float]] = {}
        self._connection_counts: Dict[str, int] = {}
        self._health_check_task: Optional[asyncio.Task] = None
        
        # Initialize stats
        self._stats.route_hits = {}
        self._stats.average_response_times = {}
        
    async def initialize(self) -> None:
        """Initialize the router"""
        self.logger.info("Initializing intelligent router...")
        self._health_check_task = asyncio.create_task(self._health_check_loop())
        self.logger.info("Intelligent router initialized")
        
    async def close(self) -> None:
        """Close the router"""
        if self._health_check_task:
            self._health_check_task.cancel()
        self.logger.info("Intelligent router closed")
        
    def add_route(
        self,
        pattern: str,
        targets: List[str],
        weights: Optional[List[float]] = None,
        strategy: Optional[RoutingStrategy] = None,
        health_check_url: Optional[str] = None
    ) -> None:
        """
        Add a new routing rule
        
        Args:
            pattern: URL pattern to match (regex)
            targets: List of target servers
            weights: Optional weights for weighted strategies
            strategy: Routing strategy for this route
            health_check_url: URL for health checking
        """
        if weights is None:
            weights = [1.0] * len(targets)
            
        if strategy is None:
            strategy = self.default_strategy
            
        route = Route(
            pattern=pattern,
            targets=targets,
            weights=weights,
            strategy=strategy,
            health_check_url=health_check_url,
            health_check_interval=self.health_check_interval,
            timeout=self.default_timeout
        )
        
        self._routes[pattern] = route
        self._stats.total_routes += 1
        
        # Initialize tracking for new targets
        for target in targets:
            self._health_status[target] = True
            self._response_times[target] = []
            self._connection_counts[target] = 0
            self._stats.route_hits[target] = 0
            self._stats.average_response_times[target] = 0.0
            
        self.logger.info(f"Added route: {pattern} -> {targets}")
        
    def remove_route(self, pattern: str) -> None:
        """Remove a routing rule"""
        if pattern in self._routes:
            route = self._routes[pattern]
            
            # Clean up tracking data
            for target in route.targets:
                self._health_status.pop(target, None)
                self._response_times.pop(target, None)
                self._connection_counts.pop(target, None)
                self._stats.route_hits.pop(target, None)
                self._stats.average_response_times.pop(target, None)
                
            del self._routes[pattern]
            self._stats.total_routes -= 1
            self.logger.info(f"Removed route: {pattern}")
            
    async def get_optimal_route(self, url: str) -> str:
        """
        Get the optimal target for a given URL
        
        Args:
            url: Target URL
            
        Returns:
            Optimal target server
        """
        self._stats.total_requests += 1
        
        # Find matching route
        route = self._find_matching_route(url)
        if not route:
            raise ValueError(f"No route found for URL: {url}")
            
        # Get available targets
        available_targets = [
            target for target in route.targets
            if self._health_status.get(target, True)
        ]
        
        if not available_targets:
            self.logger.warning(f"No healthy targets available for route: {route.pattern}")
            # Fallback to any target
            available_targets = route.targets
            
        # Select target based on strategy
        target = self._select_target(route, available_targets)
        
        # Update statistics
        self._stats.route_hits[target] = self._stats.route_hits.get(target, 0) + 1
        self._connection_counts[target] = self._connection_counts.get(target, 0) + 1
        
        return target
        
    def _find_matching_route(self, url: str) -> Optional[Route]:
        """Find the route that matches the URL"""
        for pattern, route in self._routes.items():
            if re.match(pattern, url):
                return route
        return None
        
    def _select_target(self, route: Route, available_targets: List[str]) -> None:
        """Select target based on routing strategy"""
        if not available_targets:
            return route.targets[0]  # Fallback
            
        if route.strategy == RoutingStrategy.ROUND_ROBIN:
            return self._round_robin_select(available_targets)
        elif route.strategy == RoutingStrategy.WEIGHTED_ROUND_ROBIN:
            return self._weighted_round_robin_select(route, available_targets)
        elif route.strategy == RoutingStrategy.LEAST_CONNECTIONS:
            return self._least_connections_select(available_targets)
        elif route.strategy == RoutingStrategy.RESPONSE_TIME:
            return self._response_time_select(available_targets)
        elif route.strategy == RoutingStrategy.HEALTH_BASED:
            return self._health_based_select(available_targets)
        else:
            return random.choice(available_targets)
            
    def _round_robin_select(self, targets: List[str]) -> str:
        """Round-robin selection"""
        return targets[self._stats.total_requests % len(targets)]
        
    def _weighted_round_robin_select(self, route: Route, targets: List[str]) -> str:
        """Weighted round-robin selection"""
        target_weights = []
        for target in targets:
            try:
                idx = route.targets.index(target)
                target_weights.append(route.weights[idx])
            except ValueError:
                target_weights.append(1.0)
                
        total_weight = sum(target_weights)
        rand = random.uniform(0, total_weight)
        
        current_weight = 0
        for target, weight in zip(targets, target_weights):
            current_weight += weight
            if rand <= current_weight:
                return target
                
        return targets[-1]
        
    def _least_connections_select(self, targets: List[str]) -> str:
        """Least connections selection"""
        return min(targets, key=lambda t: self._connection_counts.get(t, 0))
        
    def _response_time_select(self, targets: List[str]) -> str:
        """Response time based selection"""
        best_target = targets[0]
        best_time = self._stats.average_response_times.get(best_target, float('inf'))
        
        for target in targets[1:]:
            avg_time = self._stats.average_response_times.get(target, float('inf'))
            if avg_time < best_time:
                best_target = target
                best_time = avg_time
                
        return best_target
        
    def _health_based_select(self, targets: List[str]) -> str:
        """Health-based selection with fallback to response time"""
        healthy_targets = [
            target for target in targets
            if self._health_status.get(target, True)
        ]
        
        if healthy_targets:
            return self._response_time_select(healthy_targets)
        else:
            return self._response_time_select(targets)
            
    async def _health_check_loop(self) -> None:
        """Background health checking loop"""
        while True:
            try:
                await asyncio.sleep(self.health_check_interval)
                await self._perform_health_checks()
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error in health check loop: {e}")
                
    async def _perform_health_checks(self) -> None:
        """Perform health checks for all routes"""
        for route in self._routes.values():
            if route.health_check_url:
                for target in route.targets:
                    await self._check_target_health(target, route.health_check_url)
                    
    async def _check_target_health(self, target: str, health_url: str) -> None:
        """Check health of a specific target"""
        self._stats.health_checks += 1
        
        try:
            import aiohttp
            
            timeout = aiohttp.ClientTimeout(total=5.0)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(health_url) as response:
                    is_healthy = response.status < 500
                    self._health_status[target] = is_healthy
                    
                    if not is_healthy:
                        self._stats.failed_health_checks += 1
                        self.logger.warning(f"Health check failed for {target}")
                        
        except Exception as e:
            self._health_status[target] = False
            self._stats.failed_health_checks += 1
            self.logger.error(f"Health check error for {target}: {e}")
            
    def update_response_time(self, target: str, response_time: float) -> None:
        """Update response time for a target"""
        if target not in self._response_times:
            self._response_times[target] = []
            
        times = self._response_times[target]
        times.append(response_time)
        
        if len(times) > 100:
            times.pop(0)
            
        self._stats.average_response_times[target] = sum(times) / len(times)
        
    async def get_stats(self) -> RouterStats:
        """Get router statistics"""
        return self._stats
