"""
Secure Key Management System
Handles private keys, API keys, and sensitive credentials
"""

import os
import json
import base64
import hashlib
from typing import Dict, Optional, Any
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from pathlib import Path
import logging
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

class KeyManager:
    """
    Secure key management with encryption and hardware wallet support
    """
    
    def __init__(self, config_path: str = None):
        self.config_path = config_path or os.path.join(Path.home(), '.flash_loan_keys')
        self.keys = {}
        self.cipher = None
        self.is_initialized = False
        
        # Load environment variables
        load_dotenv()
        
        # Initialize encryption
        self._initialize_encryption()
        
    def _initialize_encryption(self):
        """Initialize encryption system"""
        try:
            # Get or create master key
            master_key = self._get_master_key()
            
            # Create cipher
            self.cipher = Fernet(master_key)
            
            # Load existing keys
            self._load_keys()
            
            self.is_initialized = True
            logger.info("Key manager initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize key manager: {e}")
            raise
    
    def _get_master_key(self) -> bytes:
        """Get or create master encryption key"""
        master_key_path = os.path.join(self.config_path, '.master')
        
        # Create config directory if it doesn't exist
        os.makedirs(self.config_path, exist_ok=True)
        
        if os.path.exists(master_key_path):
            # Load existing master key
            with open(master_key_path, 'rb') as f:
                return f.read()
        else:
            # Generate new master key
            password = os.getenv('MASTER_PASSWORD', 'default_password_change_me')
            salt = os.urandom(16)
            
            kdf = PBKDF2(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            
            key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
            
            # Save master key
            with open(master_key_path, 'wb') as f:
                f.write(key)
            
            # Set restrictive permissions (Unix-like systems)
            try:
                os.chmod(master_key_path, 0o600)
            except:
                pass
            
            return key
    
    def _load_keys(self):
        """Load encrypted keys from storage"""
        keys_file = os.path.join(self.config_path, 'keys.enc')
        
        if os.path.exists(keys_file):
            try:
                with open(keys_file, 'rb') as f:
                    encrypted_data = f.read()
                
                decrypted_data = self.cipher.decrypt(encrypted_data)
                self.keys = json.loads(decrypted_data.decode())
                
                logger.info(f"Loaded {len(self.keys)} keys from secure storage")
                
            except Exception as e:
                logger.error(f"Failed to load keys: {e}")
                self.keys = {}
    
    def _save_keys(self):
        """Save encrypted keys to storage"""
        keys_file = os.path.join(self.config_path, 'keys.enc')
        
        try:
            # Encrypt keys
            data = json.dumps(self.keys).encode()
            encrypted_data = self.cipher.encrypt(data)
            
            # Save to file
            with open(keys_file, 'wb') as f:
                f.write(encrypted_data)
            
            # Set restrictive permissions
            try:
                os.chmod(keys_file, 0o600)
            except:
                pass
            
            logger.info("Keys saved to secure storage")
            
        except Exception as e:
            logger.error(f"Failed to save keys: {e}")
            raise
    
    def add_key(self, name: str, value: str, key_type: str = 'api'):
        """
        Add a new key to secure storage
        
        Args:
            name: Key identifier
            value: Key value
            key_type: Type of key (api, private_key, etc.)
        """
        if not self.is_initialized:
            raise RuntimeError("Key manager not initialized")
        
        # Validate key
        if not name or not value:
            raise ValueError("Key name and value are required")
        
        # Store key
        self.keys[name] = {
            'value': value,
            'type': key_type,
            'added': str(os.path.getmtime(self.config_path))
        }
        
        # Save to storage
        self._save_keys()
        
        logger.info(f"Added key: {name} (type: {key_type})")
    
    def get_key(self, name: str) -> Optional[str]:
        """
        Retrieve a key from secure storage
        
        Args:
            name: Key identifier
            
        Returns:
            Key value or None if not found
        """
        if not self.is_initialized:
            raise RuntimeError("Key manager not initialized")
        
        # Check environment variables first
        env_key = os.getenv(name.upper())
        if env_key:
            return env_key
        
        # Check secure storage
        if name in self.keys:
            return self.keys[name]['value']
        
        return None
    
    def remove_key(self, name: str):
        """Remove a key from storage"""
        if name in self.keys:
            del self.keys[name]
            self._save_keys()
            logger.info(f"Removed key: {name}")
    
    def list_keys(self) -> Dict[str, str]:
        """List all stored keys (without values)"""
        return {
            name: {
                'type': info['type'],
                'added': info.get('added', 'unknown')
            }
            for name, info in self.keys.items()
        }
    
    def rotate_key(self, name: str, new_value: str):
        """Rotate an existing key"""
        if name not in self.keys:
            raise ValueError(f"Key {name} not found")
        
        # Store old key for rollback
        old_key = self.keys[name]['value']
        
        try:
            # Update key
            self.keys[name]['value'] = new_value
            self.keys[name]['rotated'] = str(os.path.getmtime(self.config_path))
            
            # Save
            self._save_keys()
            
            logger.info(f"Rotated key: {name}")
            
        except Exception as e:
            # Rollback on error
            self.keys[name]['value'] = old_key
            logger.error(f"Failed to rotate key {name}: {e}")
            raise
    
    def export_public_keys(self) -> Dict[str, str]:
        """Export public keys only (for addresses, etc.)"""
        public_keys = {}
        
        for name, info in self.keys.items():
            if info['type'] in ['address', 'public_key']:
                public_keys[name] = info['value']
        
        return public_keys
    
    def validate_keys(self) -> Dict[str, bool]:
        """Validate all stored keys"""
        validation_results = {}
        
        for name, info in self.keys.items():
            try:
                if info['type'] == 'private_key':
                    # Validate Ethereum private key format
                    is_valid = len(info['value']) == 64 or len(info['value']) == 66
                elif info['type'] == 'api':
                    # Basic API key validation
                    is_valid = len(info['value']) > 10
                else:
                    is_valid = True
                
                validation_results[name] = is_valid
                
            except Exception as e:
                validation_results[name] = False
                logger.error(f"Validation failed for {name}: {e}")
        
        return validation_results
    
    def setup_hardware_wallet(self, wallet_type: str = 'ledger'):
        """Setup hardware wallet integration"""
        # This would integrate with hardware wallet SDKs
        # Placeholder for hardware wallet setup
        logger.info(f"Hardware wallet setup for {wallet_type} - requires physical device")
        
        return {
            'status': 'pending',
            'wallet_type': wallet_type,
            'message': 'Connect your hardware wallet and follow device instructions'
        }
    
    def clear_all_keys(self, confirm: bool = False):
        """Clear all stored keys (requires confirmation)"""
        if not confirm:
            raise ValueError("Confirmation required to clear all keys")
        
        self.keys = {}
        self._save_keys()
        logger.warning("All keys cleared from storage")


class MultiSigManager:
    """
    Multi-signature wallet management for enhanced security
    """
    
    def __init__(self, required_signatures: int = 2):
        self.required_signatures = required_signatures
        self.signers = []
        self.pending_transactions = {}
        
    def add_signer(self, address: str, name: str = None):
        """Add a signer to the multi-sig"""
        signer = {
            'address': address,
            'name': name or f"Signer {len(self.signers) + 1}",
            'added': str(os.path.getmtime('.'))
        }
        
        self.signers.append(signer)
        logger.info(f"Added signer: {signer['name']} ({address})")
    
    def create_transaction(self, tx_data: Dict) -> str:
        """Create a pending multi-sig transaction"""
        tx_id = hashlib.sha256(json.dumps(tx_data).encode()).hexdigest()[:16]
        
        self.pending_transactions[tx_id] = {
            'data': tx_data,
            'signatures': [],
            'created': str(os.path.getmtime('.')),
            'status': 'pending'
        }
        
        logger.info(f"Created multi-sig transaction: {tx_id}")
        return tx_id
    
    def sign_transaction(self, tx_id: str, signer_address: str, signature: str):
        """Add a signature to a pending transaction"""
        if tx_id not in self.pending_transactions:
            raise ValueError(f"Transaction {tx_id} not found")
        
        # Verify signer
        if not any(s['address'] == signer_address for s in self.signers):
            raise ValueError(f"Unknown signer: {signer_address}")
        
        # Add signature
        self.pending_transactions[tx_id]['signatures'].append({
            'signer': signer_address,
            'signature': signature,
            'timestamp': str(os.path.getmtime('.'))
        })
        
        # Check if we have enough signatures
        if len(self.pending_transactions[tx_id]['signatures']) >= self.required_signatures:
            self.pending_transactions[tx_id]['status'] = 'ready'
            logger.info(f"Transaction {tx_id} ready for execution")
        
        return self.pending_transactions[tx_id]['status']
    
    def execute_transaction(self, tx_id: str) -> bool:
        """Execute a fully signed transaction"""
        if tx_id not in self.pending_transactions:
            raise ValueError(f"Transaction {tx_id} not found")
        
        tx = self.pending_transactions[tx_id]
        
        if tx['status'] != 'ready':
            raise ValueError(f"Transaction {tx_id} not ready (status: {tx['status']})")
        
        # Execute transaction (placeholder)
        logger.info(f"Executing multi-sig transaction: {tx_id}")
        
        # Mark as executed
        tx['status'] = 'executed'
        tx['executed'] = str(os.path.getmtime('.'))
        
        return True


# Singleton instance
key_manager = KeyManager()
multi_sig_manager = MultiSigManager()
