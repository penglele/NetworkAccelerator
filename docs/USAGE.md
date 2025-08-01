# Network Accelerator - Usage Guide

## Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

### 2. Initialize Configuration

```bash
# Create default configuration
network-accelerator init
```

### 3. Basic Usage

```python
import asyncio
from network_accelerator import NetworkAccelerator

async def main():
    async with NetworkAccelerator() as accelerator:
        response = await accelerator.accelerate_request(
            method="GET",
            url="https://httpbin.org/get"
        )
        print(f"Status: {response['status']}")

asyncio.run(main())
```

## Configuration

### Environment Variables

Set these environment variables to configure the accelerator:

```bash
# Connection settings
export NA_MAX_CONNECTIONS=100
export NA_CONNECTION_TIMEOUT=30.0

# Routing settings
export NA_ROUTING_STRATEGY=health_based

# Optimization settings
export NA_ENABLE_COMPRESSION=true
export NA_ENABLE_ENCRYPTION=false

# Performance settings
export NA_REQUEST_TIMEOUT=30.0
export NA_ENABLE_PROMETHEUS=true
```

### Configuration File

Create a `config.yaml` file:

```yaml
max_connections: 100
connection_timeout: 30.0
routing_strategy: health_based
enable_compression: true
enable_encryption: false
request_timeout: 30.0
enable_prometheus: true
log_level: INFO
```

## CLI Commands

### Initialize Configuration

```bash
network-accelerator init
```

### Make Requests

```bash
# Basic request
network-accelerator request -u https://httpbin.org/get

# POST request with data
network-accelerator request -u https://httpbin.org/post -m POST -d "Hello World"

# Request with headers
network-accelerator request -u https://api.example.com/users -H "Authorization: Bearer token"

# Multiple iterations
network-accelerator request -u https://httpbin.org/get -i 10
```

### Check Status

```bash
# View current status
network-accelerator status

# Export metrics
network-accelerator metrics -o metrics.json

# Validate configuration
network-accelerator validate
```

## Python API

### Basic Usage

```python
import asyncio
from network_accelerator import NetworkAccelerator
from network_accelerator.config.settings import AcceleratorConfig

async def basic_example():
    # Create configuration
    config = AcceleratorConfig(
        max_connections=100,
        enable_compression=True,
        enable_encryption=False
    )
    
    # Use accelerator
    async with NetworkAccelerator(config) as accelerator:
        # Make request
        response = await accelerator.accelerate_request(
            method="GET",
            url="https://httpbin.org/get",
            headers={"User-Agent": "NetworkAccelerator/1.0"}
        )
        
        print(f"Status: {response['status']}")
        print(f"Data: {response['data']}")

asyncio.run(basic_example())
```

### Advanced Configuration

```python
from network_accelerator.config.settings import AcceleratorConfig
from network_accelerator.core.router import RoutingStrategy
from network_accelerator.utils.compression import CompressionAlgorithm
from network_accelerator.utils.encryption import EncryptionLevel

config = AcceleratorConfig(
    # Connection pool settings
    max_connections=200,
    connection_timeout=30.0,
    keepalive_timeout=60.0,
    
    # Routing settings
    routing_strategy=RoutingStrategy.HEALTH_BASED,
    health_check_interval=30.0,
    
    # Optimization settings
    enable_compression=True,
    compression_algorithm=CompressionAlgorithm.GZIP,
    enable_encryption=True,
    encryption_level=EncryptionLevel.STRONG,
    
    # Performance settings
    request_timeout=30.0,
    metrics_retention=1000,
    enable_prometheus=True,
    
    # Alert thresholds
    alert_thresholds={
        'cpu_usage': 80.0,
        'memory_usage': 85.0,
        'response_time_p95': 1.0,
        'error_rate': 0.05
    }
)
```

### Routing Configuration

```python
async with NetworkAccelerator(config) as accelerator:
    # Add routes
    accelerator.add_route(
        ".*api\\.example\\.com.*",
        ["api1.example.com:8080", "api2.example.com:8080"],
        weights=[1.0, 1.0],
        strategy=RoutingStrategy.WEIGHTED_ROUND_ROBIN
    )
    
    accelerator.add_route(
        ".*cdn\\.example\\.com.*",
        ["cdn1.example.com:80", "cdn2.example.com:80", "cdn3.example.com:80"],
        strategy=RoutingStrategy.LEAST_CONNECTIONS
    )
    
    # Make requests (will be routed automatically)
    response = await accelerator.accelerate_request(
        method="GET",
        url="https://api.example.com/users"
    )
```

### Monitoring and Metrics

```python
async with NetworkAccelerator(config) as accelerator:
    # Get basic statistics
    stats = await accelerator.get_stats()
    print(f"Total requests: {stats.total_requests}")
    print(f"Success rate: {stats.successful_requests/stats.total_requests*100:.1f}%")
    print(f"Average response time: {stats.average_response_time:.3f}s")
    
    # Get detailed metrics
    metrics = await accelerator.get_performance_metrics()
    
    # System metrics
    system_metrics = metrics['monitor_metrics']['system']
    print(f"CPU usage: {system_metrics.cpu_percent:.1f}%")
    print(f"Memory usage: {system_metrics.memory_percent:.1f}%")
    print(f"Network sent: {system_metrics.network_bytes_sent:,} bytes")
    print(f"Network received: {system_metrics.network_bytes_recv:,} bytes")
    
    # Connection pool metrics
    pool_stats = metrics['connection_pool_stats']
    print(f"Active connections: {pool_stats.active_connections}")
    print(f"Total connections: {pool_stats.total_connections}")
    
    # Router metrics
    router_stats = metrics['router_stats']
    print(f"Total routes: {router_stats.total_routes}")
    print(f"Health checks: {router_stats.health_checks}")
    
    # Check for alerts
    alerts = await accelerator.monitor.get_alerts()
    if alerts:
        print("Active alerts:")
        for alert in alerts:
            print(f"  - {alert['severity']}: {alert['message']}")
```

### Compression and Encryption

```python
async with NetworkAccelerator(config) as accelerator:
    # Test compression
    test_data = b"Hello, World! " * 1000  # Large repetitive data
    
    compressed = await accelerator.compression_engine.compress(test_data)
    print(f"Original size: {len(test_data)} bytes")
    print(f"Compressed size: {len(compressed)} bytes")
    print(f"Compression ratio: {len(compressed)/len(test_data):.2%}")
    
    # Test encryption
    encrypted = await accelerator.encryption_engine.encrypt(test_data)
    decrypted = await accelerator.encryption_engine.decrypt(encrypted)
    assert decrypted == test_data
    print("Encryption/decryption successful")
```

## Examples

### Basic Examples

Run the basic examples:

```bash
# Basic usage
python examples/basic_usage.py

# Advanced usage
python examples/advanced_usage.py
```

### Custom Examples

Create your own examples:

```python
import asyncio
from network_accelerator import NetworkAccelerator

async def custom_example():
    async with NetworkAccelerator() as accelerator:
        # Configure routes for your services
        accelerator.add_route(
            ".*myapi\\.com.*",
            ["api1.myapi.com:8080", "api2.myapi.com:8080"]
        )
        
        # Make requests to your services
        urls = [
            "https://myapi.com/users",
            "https://myapi.com/products",
            "https://myapi.com/orders"
        ]
        
        for url in urls:
            try:
                response = await accelerator.accelerate_request("GET", url)
                print(f"{url}: {response['status']}")
            except Exception as e:
                print(f"{url}: Error - {e}")

asyncio.run(custom_example())
```

## Performance Tuning

### Connection Pool Tuning

```python
config = AcceleratorConfig(
    # Increase for high-traffic applications
    max_connections=500,
    
    # Adjust based on your network conditions
    connection_timeout=60.0,
    keepalive_timeout=120.0,
    
    # Increase for better connection reuse
    max_retries=5
)
```

### Routing Strategy Selection

```python
# For load balancing
config.routing_strategy = RoutingStrategy.WEIGHTED_ROUND_ROBIN

# For performance optimization
config.routing_strategy = RoutingStrategy.RESPONSE_TIME

# For high availability
config.routing_strategy = RoutingStrategy.HEALTH_BASED
```

### Compression Tuning

```python
config = AcceleratorConfig(
    # Enable compression for bandwidth optimization
    enable_compression=True,
    
    # Choose compression algorithm
    compression_algorithm=CompressionAlgorithm.GZIP,  # Good balance
    # compression_algorithm=CompressionAlgorithm.DEFLATE,  # Faster
)
```

### Monitoring Tuning

```python
config = AcceleratorConfig(
    # Increase for more detailed metrics
    metrics_retention=5000,
    
    # Decrease for more frequent updates
    collection_interval=0.5,
    
    # Enable for production monitoring
    enable_prometheus=True,
    
    # Configure alert thresholds
    alert_thresholds={
        'cpu_usage': 70.0,  # More conservative
        'memory_usage': 80.0,
        'response_time_p95': 0.5,  # Stricter
        'error_rate': 0.01  # Stricter
    }
)
```

## Troubleshooting

### Common Issues

1. **Connection Errors**
   - Increase `max_connections`
   - Check network connectivity
   - Verify target URLs

2. **Performance Issues**
   - Enable compression
   - Optimize routing strategy
   - Monitor system resources

3. **Configuration Issues**
   - Validate configuration: `network-accelerator validate`
   - Check environment variables
   - Review configuration file

### Debug Mode

```python
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

# Use accelerator with debug info
async with NetworkAccelerator(config) as accelerator:
    # Debug information will be logged
    response = await accelerator.accelerate_request("GET", "https://example.com")
```

### Health Checks

```python
async with NetworkAccelerator(config) as accelerator:
    # Check component health
    pool_stats = await accelerator.connection_pool.get_stats()
    router_stats = await accelerator.router.get_stats()
    monitor_metrics = await accelerator.monitor.get_metrics()
    
    print("Health check results:")
    print(f"Connection pool: {pool_stats}")
    print(f"Router: {router_stats}")
    print(f"Monitor: {monitor_metrics}")
```

## Best Practices

### 1. Configuration Management

- Use environment variables for sensitive settings
- Validate configuration before deployment
- Use different configurations for development/production

### 2. Routing Strategy

- Use `HEALTH_BASED` for production environments
- Use `WEIGHTED_ROUND_ROBIN` for load balancing
- Use `RESPONSE_TIME` for performance optimization

### 3. Monitoring

- Enable Prometheus metrics in production
- Set appropriate alert thresholds
- Monitor connection pool usage

### 4. Performance

- Enable compression for bandwidth optimization
- Use connection pooling effectively
- Monitor and tune based on metrics

### 5. Security

- Enable encryption for sensitive data
- Use SSL verification
- Monitor for security alerts
