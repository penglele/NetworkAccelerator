# Network Accelerator - Testing Guide

## Running Tests

### Prerequisites

```bash
# Install test dependencies
pip install -r requirements.txt

# Install the package in development mode
pip install -e .
```

### Basic Test Commands

```bash
# Run all tests
pytest

# Run tests with verbose output
pytest -v

# Run tests with coverage
pytest --cov=network_accelerator

# Run specific test file
pytest tests/test_accelerator.py

# Run specific test function
pytest tests/test_accelerator.py::test_accelerator_initialization

# Run tests in parallel
pytest -n auto
```

### Test Categories

```bash
# Unit tests
pytest tests/ -m "not integration"

# Integration tests
pytest tests/ -m "integration"

# Performance tests
pytest tests/ -m "performance"

# Security tests
pytest tests/ -m "security"
```

## Test Structure

### Unit Tests

```python
# tests/test_accelerator.py
import pytest
from network_accelerator import NetworkAccelerator

@pytest.mark.asyncio
async def test_accelerator_initialization():
    """Test accelerator initialization"""
    accelerator = NetworkAccelerator()
    assert accelerator is not None
    assert not accelerator._running

@pytest.mark.asyncio
async def test_accelerator_start_stop():
    """Test accelerator start and stop"""
    accelerator = NetworkAccelerator()
    
    await accelerator.start()
    assert accelerator._running
    
    await accelerator.stop()
    assert not accelerator._running
```

### Integration Tests

```python
# tests/test_integration.py
import pytest
import aiohttp
from network_accelerator import NetworkAccelerator

@pytest.mark.asyncio
async def test_http_request_integration():
    """Test HTTP request integration"""
    async with NetworkAccelerator() as accelerator:
        response = await accelerator.accelerate_request(
            method="GET",
            url="https://httpbin.org/get"
        )
        
        assert response['status'] == 200
        assert 'data' in response

@pytest.mark.asyncio
async def test_compression_integration():
    """Test compression integration"""
    config = AcceleratorConfig(enable_compression=True)
    
    async with NetworkAccelerator(config) as accelerator:
        test_data = b"Hello, World! " * 1000
        
        compressed = await accelerator.compression_engine.compress(test_data)
        decompressed = await accelerator.compression_engine.decompress(compressed)
        
        assert decompressed == test_data
```

### Performance Tests

```python
# tests/test_performance.py
import pytest
import asyncio
import time
from network_accelerator import NetworkAccelerator

@pytest.mark.asyncio
async def test_concurrent_requests():
    """Test concurrent request performance"""
    async with NetworkAccelerator() as accelerator:
        urls = ["https://httpbin.org/get"] * 100
        
        start_time = time.time()
        
        tasks = [
            accelerator.accelerate_request("GET", url)
            for url in urls
        ]
        
        results = await asyncio.gather(*tasks)
        end_time = time.time()
        
        total_time = end_time - start_time
        requests_per_second = len(urls) / total_time
        
        assert requests_per_second > 10  # Minimum performance threshold
        assert all(r['status'] == 200 for r in results)

@pytest.mark.asyncio
async def test_compression_performance():
    """Test compression performance"""
    config = AcceleratorConfig(enable_compression=True)
    
    async with NetworkAccelerator(config) as accelerator:
        test_data = b"Hello, World! " * 10000
        
        start_time = time.time()
        compressed = await accelerator.compression_engine.compress(test_data)
        compression_time = time.time() - start_time
        
        compression_ratio = len(compressed) / len(test_data)
        
        assert compression_time < 0.1  # Should be fast
        assert compression_ratio < 0.8  # Should compress well
```

## Test Configuration

### pytest.ini

```ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = 
    -v
    --tb=short
    --strict-markers
    --disable-warnings
markers =
    unit: Unit tests
    integration: Integration tests
    performance: Performance tests
    security: Security tests
    slow: Slow running tests
```

### conftest.py

```python
# tests/conftest.py
import pytest
import asyncio
from network_accelerator import NetworkAccelerator
from network_accelerator.config.settings import AcceleratorConfig

@pytest.fixture
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
def config():
    """Test configuration"""
    return AcceleratorConfig(
        max_connections=10,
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

@pytest.fixture
def mock_http_server():
    """Mock HTTP server for testing"""
    # Implementation for mock server
    pass
```

## Mock Testing

### HTTP Server Mock

```python
# tests/mocks.py
import aiohttp
from aiohttp import web
import asyncio

class MockHTTPServer:
    def __init__(self, port=8080):
        self.port = port
        self.app = web.Application()
        self.runner = None
        
    async def start(self):
        """Start mock server"""
        self.runner = web.AppRunner(self.app)
        await self.runner.setup()
        
        site = web.TCPSite(self.runner, 'localhost', self.port)
        await site.start()
        
    async def stop(self):
        """Stop mock server"""
        if self.runner:
            await self.runner.cleanup()
            
    def add_route(self, path, handler):
        """Add route to mock server"""
        self.app.router.add_get(path, handler)

@pytest.fixture
async def mock_server():
    """Mock HTTP server fixture"""
    server = MockHTTPServer()
    await server.start()
    yield server
    await server.stop()
```

### Network Mock

```python
# tests/test_mocks.py
import pytest
from unittest.mock import patch, AsyncMock
from network_accelerator import NetworkAccelerator

@pytest.mark.asyncio
async def test_with_mock_connection():
    """Test with mocked connection"""
    with patch('aiohttp.ClientSession') as mock_session:
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.headers = {}
        mock_response.read.return_value = b"Hello, World!"
        
        mock_session.return_value.__aenter__.return_value.request.return_value.__aenter__.return_value = mock_response
        
        async with NetworkAccelerator() as accelerator:
            response = await accelerator.accelerate_request(
                method="GET",
                url="https://example.com"
            )
            
            assert response['status'] == 200
            assert response['data'] == b"Hello, World!"
```

## Performance Benchmarking

### Benchmark Script

```python
# tests/benchmark.py
import asyncio
import time
import statistics
from network_accelerator import NetworkAccelerator

async def benchmark_requests():
    """Benchmark request performance"""
    async with NetworkAccelerator() as accelerator:
        urls = ["https://httpbin.org/get"] * 1000
        response_times = []
        
        for url in urls:
            start_time = time.time()
            
            try:
                response = await accelerator.accelerate_request("GET", url)
                end_time = time.time()
                response_times.append(end_time - start_time)
            except Exception as e:
                print(f"Request failed: {e}")
        
        # Calculate statistics
        avg_time = statistics.mean(response_times)
        p95_time = statistics.quantiles(response_times, n=20)[18]  # 95th percentile
        p99_time = statistics.quantiles(response_times, n=100)[98]  # 99th percentile
        
        print(f"Average response time: {avg_time:.3f}s")
        print(f"P95 response time: {p95_time:.3f}s")
        print(f"P99 response time: {p99_time:.3f}s")
        print(f"Total requests: {len(response_times)}")
        print(f"Success rate: {len(response_times)/1000*100:.1f}%")

if __name__ == '__main__':
    asyncio.run(benchmark_requests())
```

### Load Testing

```python
# tests/load_test.py
import asyncio
import time
from concurrent.futures import ThreadPoolExecutor
from network_accelerator import NetworkAccelerator

async def load_test():
    """Load testing with multiple concurrent users"""
    async with NetworkAccelerator() as accelerator:
        # Simulate multiple users
        async def user_session(user_id):
            urls = [f"https://httpbin.org/get?user={user_id}"] * 10
            
            for url in urls:
                try:
                    response = await accelerator.accelerate_request("GET", url)
                    print(f"User {user_id}: {response['status']}")
                except Exception as e:
                    print(f"User {user_id}: Error - {e}")
        
        # Create multiple user sessions
        user_tasks = [user_session(i) for i in range(10)]
        
        start_time = time.time()
        await asyncio.gather(*user_tasks)
        end_time = time.time()
        
        print(f"Load test completed in {end_time - start_time:.2f}s")

if __name__ == '__main__':
    asyncio.run(load_test())
```

## Continuous Integration

### GitHub Actions

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: [3.8, 3.9, 3.10, 3.11]
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v2
      with:
        python-version: ${{ matrix.python-version }}
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install -e .
    
    - name: Run tests
      run: |
        pytest --cov=network_accelerator --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v1
      with:
        file: ./coverage.xml
```

### Pre-commit Hooks

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 22.3.0
    hooks:
      - id: black
        language_version: python3
  
  - repo: https://github.com/pycqa/flake8
    rev: 4.0.1
    hooks:
      - id: flake8
  
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v0.950
    hooks:
      - id: mypy
        additional_dependencies: [types-all]
  
  - repo: local
    hooks:
      - id: pytest
        name: pytest
        entry: pytest
        language: system
        pass_filenames: false
        always_run: true
```

## Test Coverage

### Coverage Configuration

```ini
# .coveragerc
[run]
source = network_accelerator
omit = 
    */tests/*
    */test_*
    setup.py

[report]
exclude_lines =
    pragma: no cover
    def __repr__
    raise AssertionError
    raise NotImplementedError
    if 0:
    if __name__ == .__main__.:
    class .*\bProtocol\):
    @(abc\.)?abstractmethod
```

### Coverage Report

```bash
# Generate coverage report
pytest --cov=network_accelerator --cov-report=html

# View coverage report
open htmlcov/index.html

# Generate coverage badge
coverage-badge -o coverage.svg
```

## Debugging Tests

### Debug Mode

```bash
# Run tests with debug output
pytest -v -s --log-cli-level=DEBUG

# Run specific test with debugger
pytest -s --pdb tests/test_accelerator.py::test_specific_function

# Run tests with detailed traceback
pytest --tb=long
```

### Test Isolation

```python
@pytest.mark.asyncio
async def test_isolated():
    """Test with isolated environment"""
    # Each test gets fresh instances
    config = AcceleratorConfig()
    accelerator = NetworkAccelerator(config)
    
    # Test logic here
    
    # Clean up
    await accelerator.stop()
```

## Best Practices

### 1. Test Organization

- Group related tests in classes
- Use descriptive test names
- Keep tests independent and isolated

### 2. Mocking

- Mock external dependencies
- Use realistic mock data
- Test error conditions

### 3. Performance Testing

- Set realistic performance thresholds
- Test under various load conditions
- Monitor resource usage

### 4. Coverage

- Aim for high test coverage
- Focus on critical paths
- Test edge cases and error conditions

### 5. CI/CD

- Run tests on every commit
- Use multiple Python versions
- Generate coverage reports
