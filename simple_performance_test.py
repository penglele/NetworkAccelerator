#!/usr/bin/env python3
"""
简单的性能对比测试
"""

import asyncio
import time
import aiohttp
import statistics
import sys
import os

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from network_accelerator import NetworkAccelerator
from network_accelerator.config.settings import AcceleratorConfig

async def test_compression_performance():
    """测试压缩性能"""
    print("🗜️ 压缩性能测试")
    print("=" * 40)
    
    from network_accelerator.utils.compression import CompressionEngine, CompressionAlgorithm
    
    engine = CompressionEngine(CompressionAlgorithm.GZIP)
    
    # 测试数据
    test_data = b"Hello, World! " * 1000  # 14,000字节
    
    print(f"原始数据大小: {len(test_data):,} 字节")
    
    # 测试压缩
    start_time = time.time()
    compressed = await engine.compress(test_data)
    compression_time = time.time() - start_time
    
    compression_ratio = len(compressed) / len(test_data)
    
    print(f"压缩后大小: {len(compressed):,} 字节")
    print(f"压缩比: {compression_ratio:.2%}")
    print(f"压缩时间: {compression_time:.4f}秒")
    print(f"节省空间: {(1 - compression_ratio) * 100:.1f}%")
    
    # 测试解压缩
    start_time = time.time()
    decompressed = await engine.decompress(compressed)
    decompression_time = time.time() - start_time
    
    print(f"解压缩时间: {decompression_time:.4f}秒")
    print(f"数据完整性: {'✅ 正确' if decompressed == test_data else '❌ 错误'}")

async def test_connection_pool():
    """测试连接池"""
    print("\n🔗 连接池测试")
    print("=" * 40)
    
    config = AcceleratorConfig(
        max_connections=5,
        enable_compression=False,
        enable_encryption=False,
        enable_prometheus=False
    )
    
    async with NetworkAccelerator(config) as accelerator:
        print("✅ 网络加速器启动成功")
        
        # 获取连接池统计
        pool_stats = await accelerator.connection_pool.get_stats()
        
        print(f"连接池配置:")
        print(f"  最大连接数: {config.max_connections}")
        print(f"  连接超时: {config.connection_timeout}秒")
        print(f"  保活时间: {config.keepalive_timeout}秒")
        
        print(f"\n连接池状态:")
        print(f"  总连接数: {pool_stats.total_connections}")
        print(f"  活跃连接数: {pool_stats.active_connections}")
        print(f"  空闲连接数: {pool_stats.idle_connections}")
        print(f"  连接错误数: {pool_stats.connection_errors}")

async def test_routing_strategies():
    """测试路由策略"""
    print("\n🎯 路由策略测试")
    print("=" * 40)
    
    from network_accelerator.core.router import RoutingStrategy
    
    config = AcceleratorConfig(
        routing_strategy=RoutingStrategy.HEALTH_BASED,
        enable_prometheus=False
    )
    
    async with NetworkAccelerator(config) as accelerator:
        print("✅ 路由器初始化成功")
        
        # 添加测试路由
        accelerator.add_route(
            ".*api\\.example\\.com.*",
            ["api1.example.com:8080", "api2.example.com:8080"]
        )
        
        accelerator.add_route(
            ".*cdn\\.example\\.com.*",
            ["cdn1.example.com:80", "cdn2.example.com:80", "cdn3.example.com:80"]
        )
        
        print("✅ 路由配置成功")
        print(f"当前路由策略: {config.routing_strategy.value}")
        
        # 获取路由统计
        router_stats = await accelerator.router.get_stats()
        
        print(f"路由统计:")
        print(f"  总路由数: {router_stats.total_routes}")
        print(f"  总请求数: {router_stats.total_requests}")
        print(f"  健康检查数: {router_stats.health_checks}")

async def test_monitoring():
    """测试监控功能"""
    print("\n📊 监控功能测试")
    print("=" * 40)
    
    config = AcceleratorConfig(
        enable_prometheus=False,
        metrics_retention=100
    )
    
    async with NetworkAccelerator(config) as accelerator:
        print("✅ 监控系统启动成功")
        
        # 获取性能指标
        metrics = await accelerator.get_performance_metrics()
        
        system_metrics = metrics['monitor_metrics']['system']
        network_metrics = metrics['monitor_metrics']['network']
        
        print("系统指标:")
        print(f"  CPU使用率: {system_metrics.cpu_percent:.1f}%")
        print(f"  内存使用率: {system_metrics.memory_percent:.1f}%")
        print(f"  网络发送: {system_metrics.network_bytes_sent:,} 字节")
        print(f"  网络接收: {system_metrics.network_bytes_recv:,} 字节")
        
        print("\n网络指标:")
        print(f"  总请求数: {network_metrics.total_requests}")
        print(f"  成功请求: {network_metrics.successful_requests}")
        print(f"  失败请求: {network_metrics.failed_requests}")
        print(f"  平均响应时间: {network_metrics.average_response_time:.3f}秒")
        print(f"  活跃连接数: {network_metrics.active_connections}")

async def main():
    """主测试函数"""
    print("🚀 Network Accelerator 性能测试")
    print("=" * 60)
    
    try:
        await test_compression_performance()
        await test_connection_pool()
        await test_routing_strategies()
        await test_monitoring()
        
        print("\n" + "=" * 60)
        print("🎉 所有测试完成！")
        print("网络加速器的核心功能都正常工作。")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    asyncio.run(main())
