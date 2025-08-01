"""
Data encryption utilities for secure network communication
"""

import asyncio
import logging
import base64
from typing import Optional, Dict, Any
from enum import Enum
from cryptography.fernet import Fernet


class EncryptionLevel(Enum):
    """Encryption levels"""
    NONE = "none"
    BASIC = "basic"
    STRONG = "strong"


class EncryptionEngine:
    """
    Secure encryption engine supporting multiple encryption levels
    and automatic key management.
    """
    
    def __init__(self, encryption_level: EncryptionLevel = EncryptionLevel.BASIC):
        self.encryption_level = encryption_level
        self.logger = logging.getLogger(__name__)
        
        # Encryption key
        self._key: Optional[bytes] = None
        self._fernet: Optional[Fernet] = None
        
        # Encryption statistics
        self._encryption_stats = {
            'total_encrypted': 0,
            'total_decrypted': 0,
            'encryption_times': [],
            'decryption_times': []
        }
        
        # Initialize encryption
        self._initialize_encryption()
        
    def _initialize_encryption(self) -> None:
        """Initialize encryption with appropriate key"""
        if self.encryption_level == EncryptionLevel.NONE:
            return
            
        try:
            # Generate a secure key
            if self.encryption_level == EncryptionLevel.BASIC:
                # Use a simple key for basic encryption
                key = b'network_accelerator_basic_key_32bytes_long!!'
            else:
                # Generate a strong key for strong encryption
                key = Fernet.generate_key()
                
            self._key = key
            self._fernet = Fernet(key)
            
            self.logger.info(f"Encryption initialized with level: {self.encryption_level.value}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize encryption: {e}")
            self.encryption_level = EncryptionLevel.NONE
            
    async def encrypt(self, data: bytes) -> bytes:
        """
        Encrypt data using the configured encryption level
        
        Args:
            data: Raw data to encrypt
            
        Returns:
            Encrypted data
        """
        if not data or self.encryption_level == EncryptionLevel.NONE:
            return data
            
        if not self._fernet:
            self.logger.warning("Encryption not initialized, returning original data")
            return data
            
        start_time = asyncio.get_event_loop().time()
        
        try:
            # Encrypt data
            encrypted = await self._encrypt_data(data)
            
            # Update statistics
            encryption_time = asyncio.get_event_loop().time() - start_time
            self._update_encryption_stats(len(data), encryption_time, is_encryption=True)
            
            return encrypted
            
        except Exception as e:
            self.logger.error(f"Encryption failed: {e}")
            return data
            
    async def decrypt(self, data: bytes) -> bytes:
        """
        Decrypt data using the configured encryption level
        
        Args:
            data: Encrypted data to decrypt
            
        Returns:
            Decrypted data
        """
        if not data or self.encryption_level == EncryptionLevel.NONE:
            return data
            
        if self._fernet:
            self.logger.warning("Encryption not initialized, returning original data")
            return data
            
        start_time = asyncio.get_event_loop().time()
        
        try:
            # Decrypt data
            decrypted = await self._decrypt_data(data)
            
            # Update statistics
            decryption_time = asyncio.get_event_loop().time() - start_time
            self._update_encryption_stats(len(data), decryption_time, is_encryption=False)
            
            return decrypted
            
        except Exception as e:
            self.logger.error(f"Decryption failed: {e}")
            return data
            
    async def _encrypt_data(self, data: bytes) -> bytes:
        """Encrypt data using Fernet"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._fernet.encrypt, data)
        
    async def _decrypt_data(self, data: bytes) -> bytes:
        """Decrypt data using Fernet"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._fernet.decrypt, data)
        
    def _update_encryption_stats(self, data_size: int, operation_time: float, is_encryption: bool) -> None:
        """Update encryption/decryption statistics"""
        if is_encryption:
            self._encryption_stats['total_encrypted'] += data_size
            self._encryption_stats['encryption_times'].append(operation_time)
            
            # Keep only last 1000 times
            if len(self._encryption_stats['encryption_times']) > 1000:
                self._encryption_stats['encryption_times'].pop(0)
        else:
            self._encryption_stats['total_decrypted'] += data_size
            self._encryption_stats['decryption_times'].append(operation_time)
            
            # Keep only last 1000 times
            if len(self._encryption_stats['decryption_times']) > 1000:
                self._encryption_stats['decryption_times'].pop(0)
                
    def get_encryption_stats(self) -> Dict[str, Any]:
        """Get encryption statistics"""
        return {
            'encryption_level': self.encryption_level.value,
            'total_encrypted': self._encryption_stats['total_encrypted'],
            'total_decrypted': self._encryption_stats['total_decrypted'],
            'average_encryption_time': (
                sum(self._encryption_stats['encryption_times']) / len(self._encryption_stats['encryption_times'])
                if self._encryption_stats['encryption_times'] else 0.0
            ),
            'average_decryption_time': (
                sum(self._encryption_stats['decryption_times']) / len(self._encryption_stats['decryption_times'])
                if self._encryption_stats['decryption_times'] else 0.0
            ),
            'total_encryptions': len(self._encryption_stats['encryption_times']),
            'total_decryptions': len(self._encryption_stats['decryption_times'])
        }
        
    def is_encrypted(self, data: bytes) -> bool:
        """
        Check if data appears to be encrypted
        
        Args:
            data: Data to check
            
        Returns:
            True if data appears to be encrypted
        """
        if not data:
            return False
            
        # Check for Fernet format (base64 with specific structure)
        try:
            # Try to decode as base64
            decoded = base64.urlsafe_b64decode(data)
            # Fernet tokens are 32 bytes
            return len(decoded) >= 32
        except Exception:
            return False
            
    def change_encryption_level(self, new_level: EncryptionLevel) -> None:
        """
        Change encryption level (requires re-initialization)
        
        Args:
            new_level: New encryption level
        """
        self.encryption_level = new_level
        self._initialize_encryption()
        
    def get_key_info(self) -> Dict[str, Any]:
        """Get information about the current encryption key"""
        if not self._key:
            return {'status': 'not_initialized'}
            
        return {
            'status': 'initialized',
            'level': self.encryption_level.value,
            'key_length': len(self._key),
            'key_preview': self._key[:8].hex() + '...' if len(self._key) > 8 else self._key.hex()
        }
