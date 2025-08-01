"""
Configuration settings for network accelerator
"""

import os
import yaml
import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from pathlib import Path

from ..core.router import RoutingStrategy
from ..utils.compression import CompressionAlgorithm
from ..utils.encryption import EncryptionLevel


@dataclass
class AcceleratorConfig:
    """Configuration for network accelerator"""
    
    # Connection pool settings
    max_connections: int = 100
    connection_timeout: float = 30.0
    keepalive_timeout: float = 60.0
    max_retries: int = 3
    
    # Routing settings
    routing_strategy: RoutingStrategy = RoutingStrategy.HEALTH_BASED
    health_check_interval: float = 30.0
    default_timeout: float = 5.0
    
    # Optimization settings
    enable_compression: bool = True
    compression_algorithm: CompressionAlgorithm = CompressionAlgorithm.GZIP
    enable_encryption: bool = False
    encryption_level: EncryptionLevel = EncryptionLevel.BASIC
    
    # Performance settings
    request_timeout: float = 30.0
    metrics_retention: int = 1000
    collection_interval: float = 1.0
    enable_prometheus: bool = True
    
    # Logging settings
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Security settings
    enable_ssl_verification: bool = True
    ssl_cert_path: Optional[str] = None
    ssl_key_path: Optional[str] = None
    
    # Monitoring settings
    enable_alerts: bool = True
    alert_thresholds: Dict[str, float] = field(default_factory=lambda: {
        'cpu_usage': 80.0,
        'memory_usage': 85.0,
        'response_time_p95': 1.0,
        'error_rate': 0.05
    })
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'AcceleratorConfig':
        """Create config from dictionary"""
        # Convert string values to enums
        if 'routing_strategy' in config_dict:
            config_dict['routing_strategy'] = RoutingStrategy(config_dict['routing_strategy'])
        if 'compression_algorithm' in config_dict:
            config_dict['compression_algorithm'] = CompressionAlgorithm(config_dict['compression_algorithm'])
        if 'encryption_level' in config_dict:
            config_dict['encryption_level'] = EncryptionLevel(config_dict['encryption_level'])
            
        return cls(**config_dict)
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        config_dict = {}
        
        for field_name, field_value in self.__dict__.items():
            if isinstance(field_value, (RoutingStrategy, CompressionAlgorithm, EncryptionLevel)):
                config_dict[field_name] = field_value.value
            else:
                config_dict[field_name] = field_value
                
        return config_dict
        
    def validate(self) -> bool:
        """Validate configuration"""
        errors = []
        
        # Validate connection settings
        if self.max_connections <= 0:
            errors.append("max_connections must be positive")
        if self.connection_timeout <= 0:
            errors.append("connection_timeout must be positive")
        if self.keepalive_timeout <= 0:
            errors.append("keepalive_timeout must be positive")
            
        # Validate timeout settings
        if self.request_timeout <= 0:
            errors.append("request_timeout must be positive")
        if self.health_check_interval <= 0:
            errors.append("health_check_interval must be positive")
            
        # Validate performance settings
        if self.metrics_retention <= 0:
            errors.append("metrics_retention must be positive")
        if self.collection_interval <= 0:
            errors.append("collection_interval must be positive")
            
        # Validate alert thresholds
        for threshold_name, threshold_value in self.alert_thresholds.items():
            if threshold_value < 0 or threshold_value > 100:
                errors.append(f"alert threshold {threshold_name} must be between 0 and 100")
                
        if errors:
            raise ValueError(f"Configuration validation failed: {'; '.join(errors)}")
            
        return True


def load_config(config_path: Optional[str] = None) -> AcceleratorConfig:
    """
    Load configuration from file or environment
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        AcceleratorConfig instance
    """
    # Try to load from file
    if config_path and os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config_dict = yaml.safe_load(f)
            return AcceleratorConfig.from_dict(config_dict)
        except Exception as e:
            logging.warning(f"Failed to load config from {config_path}: {e}")
            
    # Try to load from environment variables
    config_dict = {}
    
    # Connection pool settings
    if os.getenv('NA_MAX_CONNECTIONS'):
        config_dict['max_connections'] = int(os.getenv('NA_MAX_CONNECTIONS'))
    if os.getenv('NA_CONNECTION_TIMEOUT'):
        config_dict['max_connections'] = float(os.getenv('NA_CONNECTION_TIMEOUT'))
    if os.getenv('NA_KEEPALIVE_TIMEOUT'):
        config_dict['keepalive_timeout'] = float(os.getenv('NA_KEEPALIVE_TIMEOUT'))
        
    # Routing settings
    if os.getenv('NA_ROUTING_STRATEGY'):
        config_dict['routing_strategy'] = os.getenv('NA_ROUTING_STRATEGY')
    if os.getenv('NA_HEALTH_CHECK_INTERVAL'):
        config_dict['health_check_interval'] = float(os.getenv('NA_HEALTH_CHECK_INTERVAL'))
        
    # Optimization settings
    if os.getenv('NA_ENABLE_COMPRESSION'):
        config_dict['enable_compression'] = os.getenv('NA_ENABLE_COMPRESSION').lower() == 'true'
    if os.getenv('NA_COMPRESSION_ALGORITHM'):
        config_dict['compression_algorithm'] = os.getenv('NA_COMPRESSION_ALGORITHM')
    if os.getenv('NA_ENABLE_ENCRYPTION'):
        config_dict['enable_encryption'] = os.getenv('NA_ENABLE_ENCRYPTION').lower() == 'true'
    if os.getenv('NA_ENCRYPTION_LEVEL'):
        config_dict['encryption_level'] = os.getenv('NA_ENCRYPTION_LEVEL')
        
    # Performance settings
    if os.getenv('NA_REQUEST_TIMEOUT'):
        config_dict['request_timeout'] = float(os.getenv('NA_REQUEST_TIMEOUT'))
    if os.getenv('NA_METRICS_RETENTION'):
        config_dict['metrics_retention'] = int(os.getenv('NA_METRICS_RETENTION'))
    if os.getenv('NA_COLLECTION_INTERVAL'):
        config_dict['collection_interval'] = float(os.getenv('NA_COLLECTION_INTERVAL'))
    if os.getenv('NA_ENABLE_PROMETHEUS'):
        config_dict['enable_prometheus'] = os.getenv('NA_ENABLE_PROMETHEUS').lower() == 'true'
        
    # Logging settings
    if os.getenv('NA_LOG_LEVEL'):
        config_dict['log_level'] = os.getenv('NA_LOG_LEVEL')
        
    # Security settings
    if os.getenv('NA_ENABLE_SSL_VERIFICATION'):
        config_dict['enable_ssl_verification'] = os.getenv('NA_ENABLE_SSL_VERIFICATION').lower() == 'true'
    if os.getenv('NA_SSL_CERT_PATH'):
        config_dict['ssl_cert_path'] = os.getenv('NA_SSL_CERT_PATH')
    if os.getenv('NA_SSL_KEY_PATH'):
        config_dict['ssl_key_path'] = os.getenv('NA_SSL_KEY_PATH')
        
    # Create config from environment variables
    if config_dict:
        return AcceleratorConfig.from_dict(config_dict)
        
    # Return default config
    return AcceleratorConfig()


def save_config(config: AcceleratorConfig, config_path: str) -> None:
    """
    Save configuration to file
    
    Args:
        config: AcceleratorConfig instance
        config_path: Path to save configuration file
    """
    config_dict = config.to_dict()
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(config_path), exist_ok=True)
    
    # Save to file
    with open(config_path, 'w') as f:
        yaml.dump(config_dict, f, default_flow_style=False, indent=2)
        
    logging.info(f"Configuration saved to {config_path}")


def get_default_config_path() -> str:
    """Get default configuration file path"""
    config_dir = os.path.expanduser("~/.network_accelerator")
    return os.path.join(config_dir, "config.yaml")


def create_default_config() -> None:
    """Create default configuration file"""
    config = AcceleratorConfig()
    config_path = get_default_config_path()
    save_config(config, config_path)
    print(f"Default configuration created at: {config_path}")
