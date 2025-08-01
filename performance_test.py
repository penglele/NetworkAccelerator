#!/usr/bin/env python3
"""
性能对比测试 - 验证网络加速效果
"""

import asyncio
import time
import aiohttp
import statistics
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from network_accelerator import NetworkAccelerator
from network_accelerator.config.settings import AcceleratorConfig

async def test_normal_request(url, iterations=10):
    """测试普通网络请求"""
    print(f"🔄 测试普通网络请求 ({iterations} 次)...")
    
    response_times = []
    successful_requests = 0
    
    async with aiohttp.ClientSession() as session:
        for i in range(iterations):
            start_time = time.time()
            try:
                async with session.get(url) as response:
                    await response.read()
                    end_time = time.time()
                    response_time = end_time - start_time
                    response_times.append(response_time)
                    successful_requests += 1
                    print(f"  请求 {i+1}: {response_time:.3f}s")
            except Exception as e:
                print(f"  请求 {i+1}: 失败 - {e}")
    
    if response_times:
        avg_time = statistics.mean(response_times)
        min_time = min(response_times)
        max_time = max(response_times)
        
        print(f"✅ 普通请求结果:")
        print(f"  成功请求: {successful_requests}/{iterations}")
        print(f"  平均时间: {avg_time:.3f}s")
        print(f"  最快时间: {min_time:.3f}s")
        print(f"  最慢时间: {max_time:.3f}s")
        
        return avg_time, response_times
    else:
        print("❌ 所有普通请求都失败了")
        return None, []

async def test_accelerated_request(url, iterations=10):
    """测试加速网络请求"""
    print(f"🚀 测试加速网络请求 ({iterations} 次)...")
    
    config = AcceleratorConfig(
        max_connections=50,
        enable_compression=True,
        enable_encryption=False,
        enable_prometheus=False
    )
    
    response_times = []
    successful_requests = 0
    
    async with NetworkAccelerator(config) as accelerator:
        # 添加路由
        accelerator.add_route(".*", [url.split("//")[1].split("/")[0]])
        
        for i in range(iterations):
            start_time = time.time()
            try:
                response = await accelerator.accelerate_request("GET", url)
                end_time = time.time()
                response_time = end_time - start_time
                response_times.append(response_time)
                successful_requests += 1
                print(f"  请求 {i+1}: {response_time:.3f}s")
            except Exception as e:
                print(f"  请求 {i+1}: 失败 - {e}")
    
    if response_times:
        avg_time = statistics.mean(response_times)
        min_time = min(response_times)
        max_time = max(response_times)
        
        print(f"✅ 加速请求结果:")
        print(f"  成功请求: {successful_requests}/{iterations}")
        print(f"  平均时间: {avg_time:.3f}s")
        print(f"  最快时间: {min_time:.3f}s")
        print(f"  最慢时间: {max_time:.3f}s")
        
        return avg_time, response_times
    else:
        print("❌ 所有加速请求都失败了")
        return None, []

async def test_compression_effect():
    """测试压缩效果"""
    print("\n🗜️ 测试压缩效果...")
    
    from network_accelerator.utils.compression import CompressionEngine, CompressionAlgorithm
    
    engine = CompressionEngine(CompressionAlgorithm.GZIP)
    
    # 测试不同类型的数据
    test_cases = [
        ("重复文本", b"Hello, World! " * 1000),
        ("JSON数据", b'{"key": "value", "array": [1, 2, 3, 4, 5]}' * 100),
        ("HTML数据", b"<html><body><h1>Title</h1><p>Content</p></body></html>" * 50),
        ("随机数据", b"Random data that doesn't compress well" * 100)
    ]
    
    for name, data in test_cases:
        print(f"\n📦 {name}:")
        print(f"  原始大小: {len(data):,} 字节")
        
        compressed = await engine.compress(data)
        compression_ratio = len(compressed) / len(data)
        
        print(f"  压缩后: {len(compressed):,} 字节")
        print(f"  压缩比: {compression_ratio:.2%}")
        print(f"  节省空间: {(1 - compression_ratio) * 100:.1f}%")

async def test_connection_pool_effect():
    """测试连接池效果"""
    print("\n🔗 测试连接池效果...")
    
    config = AcceleratorConfig(
        max_connections=10,
        enable_compression=False,
        enable_encryption=False,
        enable_prometheus=False
    )
    
    async with NetworkAccelerator(config) as accelerator:
        # 获取连接池统计
        pool_stats = await accelerator.connection_pool.get_stats()
        
        print(f"📊 连接池统计:")
        print(f"  最大连接数: {config.max_connections}")
        print(f"  总连接数: {pool_stats.total_connections}")
        print(f"  活跃连接数: {pool_stats.active_connections}")
        print(f"  空闲连接数: {pool_stats.idle_connections}")
        print(f"  连接错误数: {pool_stats.connection_errors}")

async def main():
    """主测试函数"""
    print("🚀 Network Accelerator 性能对比测试")
    print("=" * 60)
    
    # 测试URL
    test_url = "https://httpbin.org/get"
    iterations = 5  # 减少测试次数避免网络问题
    
    try:
        # 1. 测试普通请求
        normal_avg, normal_times = await test_normal_request(test_url, iterations)
        
        print("\n" + "=" * 60)
        
        # 2. 测试加速请求
        accelerated_avg, accelerated_times = await test_accelerated_request(test_url, iterations)
        
        print("\n" + "=" * 60)
        
        # 3. 性能对比
        if normal_avg and accelerated_avg:
            improvement = (normal_avg - accelerated_avg) / normal_avg * 100
            
            print("�� 性能对比结果:")
            print(f"  普通请求平均时间: {normal_avg:.3f}s")
            print(f"  加速请求平均时间: {accelerated_avg:.3f}s")
            
            if improvement > 0:
                print(f"  🎉 性能提升: {improvement:.1f}%")
            else:
                print(f"  ⚠️ 性能变化: {improvement:.1f}%")
        
        # 4. 测试压缩效果
        await test_compression_effect()
        
        # 5. 测试连接池效果
        await test_connection_pool_effect()
        
        print("\n" + "=" * 60)
        print("🎉 性能测试完成！")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    asyncio.run(main())
