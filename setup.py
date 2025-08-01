from setuptools import setup, find_packages

setup(
    name="network-accelerator",
    version="1.0.0",
    description="High-performance network accelerator with intelligent routing and optimization",
    author="Network Architect",
    author_email="architect@network.com",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "asyncio>=3.4.3",
        "aiohttp>=3.8.5",
        "uvloop>=0.17.0",
        "cryptography>=41.0.3",
        "psutil>=5.9.5",
        "prometheus-client>=0.17.1",
        "pyyaml>=6.0.1",
        "click>=8.1.7",
        "rich>=13.4.2",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-asyncio>=0.21.1",
            "black>=23.7.0",
            "flake8>=6.0.0",
            "mypy>=1.5.1",
        ]
    },
    entry_points={
        "console_scripts": [
            "network-accelerator=network_accelerator.cli:main",
        ],
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
