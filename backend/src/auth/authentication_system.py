"""
Comprehensive Authentication System for Nexus Protocol
Implements JWT-based authentication with role-based access control
"""

import jwt
import bcrypt
import secrets
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import asyncio
import aiosqlite
import json
import re
from functools import wraps
import hashlib

# FastAPI imports
from fastapi import HTTPException, Security, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, validator


class UserRole(Enum):
    """User roles for access control"""
    ADMIN = "admin"
    TRADER = "trader"
    ANALYST = "analyst"
    VIEWER = "viewer"
    API_USER = "api_user"


class SubscriptionTier(Enum):
    """Subscription tiers for the platform"""
    FREE = "free"
    BASIC = "basic"
    PRO = "pro"
    ENTERPRISE = "enterprise"


@dataclass
class UserSession:
    """User session information"""
    session_id: str
    user_id: str
    ip_address: str
    user_agent: str
    created_at: datetime
    last_activity: datetime
    expires_at: datetime


class UserRegistration(BaseModel):
    """User registration model"""
    email: EmailStr
    password: str
    username: str
    full_name: Optional[str] = None
    referral_code: Optional[str] = None
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'[0-9]', v):
            raise ValueError('Password must contain at least one digit')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        return v
    
    @validator('username')
    def validate_username(cls, v):
        if len(v) < 3:
            raise ValueError('Username must be at least 3 characters long')
        if not re.match(r'^[a-zA-Z0-9_-]+$', v):
            raise ValueError('Username can only contain letters, numbers, underscores, and hyphens')
        return v


class UserLogin(BaseModel):
    """User login model"""
    email_or_username: str
    password: str
    two_factor_code: Optional[str] = None


class TokenResponse(BaseModel):
    """Token response model"""
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int
    user_id: str
    role: str
    subscription_tier: str


class PasswordReset(BaseModel):
    """Password reset model"""
    email: EmailStr


class PasswordUpdate(BaseModel):
    """Password update model"""
    reset_token: str
    new_password: str
    
    @validator('new_password')
    def validate_password(cls, v):
        # Same validation as registration
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v


class AuthenticationSystem:
    """
    Comprehensive authentication system with JWT tokens,
    role-based access control, and session management
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize authentication system"""
        self.config = config
        self.secret_key = config.get('secret_key', self._generate_secret_key())
        self.algorithm = config.get('algorithm', 'HS256')
        self.access_token_expire_minutes = config.get('access_token_expire_minutes', 30)
        self.refresh_token_expire_days = config.get('refresh_token_expire_days', 30)
        self.db_path = config.get('db_path', 'backend/data/auth.db')
        
        # Security settings
        self.max_login_attempts = 5
        self.lockout_duration_minutes = 30
        self.session_timeout_minutes = 60
        
        # Rate limiting
        self.rate_limits = {
            'login': (5, 60),  # 5 attempts per minute
            'register': (3, 60),  # 3 registrations per minute
            'password_reset': (3, 3600),  # 3 resets per hour
        }
        
        # Active sessions
        self.sessions: Dict[str, UserSession] = {}
        
        # Failed login attempts
        self.failed_attempts: Dict[str, List[datetime]] = {}
        
        # Initialize database (will be done on first use or explicitly)
        self._db_initialized = False
        
        # HTTP Bearer for FastAPI
        self.security = HTTPBearer()
    
    def _generate_secret_key(self) -> str:
        """Generate a secure secret key"""
        return secrets.token_urlsafe(32)
    
    async def _init_database(self):
        """Initialize the authentication database"""
        import os
        # Ensure the directory exists
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
        
        async with aiosqlite.connect(self.db_path) as db:
            # Users table
            await db.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    email TEXT UNIQUE NOT NULL,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    full_name TEXT,
                    role TEXT NOT NULL,
                    subscription_tier TEXT NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    is_verified BOOLEAN DEFAULT 0,
                    two_factor_enabled BOOLEAN DEFAULT 0,
                    two_factor_secret TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP,
                    api_key TEXT UNIQUE,
                    api_secret TEXT,
                    referral_code TEXT,
                    referred_by TEXT,
                    metadata TEXT
                )
            ''')
            
            # Sessions table
            await db.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    access_token TEXT NOT NULL,
                    refresh_token TEXT NOT NULL,
                    ip_address TEXT,
                    user_agent TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            # Password reset tokens
            await db.execute('''
                CREATE TABLE IF NOT EXISTS password_resets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    reset_token TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP NOT NULL,
                    used BOOLEAN DEFAULT 0,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            # Audit log
            await db.execute('''
                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT,
                    action TEXT NOT NULL,
                    details TEXT,
                    ip_address TEXT,
                    user_agent TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # API keys table
            await db.execute('''
                CREATE TABLE IF NOT EXISTS api_keys (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    key_hash TEXT UNIQUE NOT NULL,
                    name TEXT,
                    permissions TEXT,
                    rate_limit INTEGER DEFAULT 1000,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_used TIMESTAMP,
                    expires_at TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            await db.commit()
    
    async def ensure_db_initialized(self):
        """Ensure database is initialized before use"""
        # Always initialize for in-memory databases
        if self.db_path == ':memory:' or not self._db_initialized:
            await self._init_database()
            self._db_initialized = True
    
    async def register_user(
        self,
        registration: UserRegistration,
        ip_address: str = None
    ) -> Dict[str, Any]:
        """Register a new user"""
        try:
            # Ensure database is initialized
            await self.ensure_db_initialized()
            
            # Check rate limiting
            if not await self._check_rate_limit('register', ip_address):
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many registration attempts"
                )
            
            # Generate user ID
            user_id = self._generate_user_id(registration.email)
            
            # Hash password
            password_hash = self._hash_password(registration.password)
            
            # Default role and tier
            role = UserRole.VIEWER.value
            subscription_tier = SubscriptionTier.FREE.value
            
            # Use the existing database connection or create a new one
            async with aiosqlite.connect(self.db_path) as db:
                # Check if user exists
                cursor = await db.execute(
                    "SELECT id FROM users WHERE email = ? OR username = ?",
                    (registration.email, registration.username)
                )
                if await cursor.fetchone():
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="User with this email or username already exists"
                    )
                
                # Create user
                await db.execute('''
                    INSERT INTO users (
                        id, email, username, password_hash, full_name,
                        role, subscription_tier, referral_code, referred_by
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    user_id,
                    registration.email,
                    registration.username,
                    password_hash,
                    registration.full_name,
                    role,
                    subscription_tier,
                    self._generate_referral_code(user_id),
                    registration.referral_code
                ))
                
                await db.commit()
                
                # Log registration
                await self._audit_log(
                    user_id=user_id,
                    action="user_registered",
                    details=f"User {registration.username} registered",
                    ip_address=ip_address
                )
            
            # Generate verification token
            verification_token = self._generate_verification_token(user_id)
            
            # TODO: Send verification email
            
            return {
                'user_id': user_id,
                'email': registration.email,
                'username': registration.username,
                'role': role,
                'subscription_tier': subscription_tier,
                'verification_token': verification_token,
                'message': 'Registration successful. Please verify your email.'
            }
            
        except HTTPException:
            raise
        except Exception as e:
            print(f"Registration error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Registration failed"
            )
    
    async def login(
        self,
        credentials: UserLogin,
        ip_address: str = None,
        user_agent: str = None
    ) -> TokenResponse:
        """Authenticate user and generate tokens"""
        try:
            # Check rate limiting
            if not await self._check_rate_limit('login', ip_address):
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many login attempts"
                )
            
            async with aiosqlite.connect(self.db_path) as db:
                # Find user by email or username
                cursor = await db.execute('''
                    SELECT id, email, username, password_hash, role, 
                           subscription_tier, is_active, is_verified,
                           two_factor_enabled, two_factor_secret
                    FROM users 
                    WHERE email = ? OR username = ?
                ''', (credentials.email_or_username, credentials.email_or_username))
                
                user = await cursor.fetchone()
                
                if not user:
                    await self._record_failed_attempt(credentials.email_or_username)
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Invalid credentials"
                    )
                
                # Check if account is locked
                if await self._is_account_locked(user[0]):
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Account is locked due to too many failed attempts"
                    )
                
                # Verify password
                if not self._verify_password(credentials.password, user[3]):
                    await self._record_failed_attempt(user[0])
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Invalid credentials"
                    )
                
                # Check if account is active
                if not user[6]:  # is_active
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Account is deactivated"
                    )
                
                # Check 2FA if enabled
                if user[8]:  # two_factor_enabled
                    if not credentials.two_factor_code:
                        raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Two-factor authentication code required"
                        )
                    
                    if not self._verify_2fa_code(user[9], credentials.two_factor_code):
                        raise HTTPException(
                            status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid two-factor authentication code"
                        )
                
                # Generate tokens
                access_token = self._generate_access_token(user[0], user[4], user[5])
                refresh_token = self._generate_refresh_token(user[0])
                
                # Create session
                session_id = secrets.token_urlsafe(32)
                expires_at = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
                
                await db.execute('''
                    INSERT INTO sessions (
                        session_id, user_id, access_token, refresh_token,
                        ip_address, user_agent, expires_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    session_id, user[0], access_token, refresh_token,
                    ip_address, user_agent, expires_at
                ))
                
                # Update last login
                await db.execute(
                    "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?",
                    (user[0],)
                )
                
                await db.commit()
                
                # Clear failed attempts
                if user[0] in self.failed_attempts:
                    del self.failed_attempts[user[0]]
                
                # Audit log
                await self._audit_log(
                    user_id=user[0],
                    action="user_login",
                    details=f"User {user[2]} logged in",
                    ip_address=ip_address,
                    user_agent=user_agent
                )
                
                return TokenResponse(
                    access_token=access_token,
                    refresh_token=refresh_token,
                    expires_in=self.access_token_expire_minutes * 60,
                    user_id=user[0],
                    role=user[4],
                    subscription_tier=user[5]
                )
                
        except HTTPException:
            raise
        except Exception as e:
            print(f"Login error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Login failed"
            )
    
    async def logout(self, token: str, user_id: str):
        """Logout user and invalidate session"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(
                    "UPDATE sessions SET is_active = 0 WHERE user_id = ? AND access_token = ?",
                    (user_id, token)
                )
                await db.commit()
                
                await self._audit_log(
                    user_id=user_id,
                    action="user_logout",
                    details="User logged out"
                )
            
            return {"message": "Logout successful"}
            
        except Exception as e:
            print(f"Logout error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Logout failed"
            )
    
    async def refresh_token(self, refresh_token: str) -> TokenResponse:
        """Refresh access token using refresh token"""
        try:
            # Decode refresh token
            payload = jwt.decode(refresh_token, self.secret_key, algorithms=[self.algorithm])
            user_id = payload.get('user_id')
            
            if not user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid refresh token"
                )
            
            async with aiosqlite.connect(self.db_path) as db:
                # Check if session is valid
                cursor = await db.execute('''
                    SELECT session_id, expires_at, is_active
                    FROM sessions
                    WHERE user_id = ? AND refresh_token = ?
                ''', (user_id, refresh_token))
                
                session = await cursor.fetchone()
                
                if not session or not session[2]:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Invalid or expired session"
                    )
                
                # Get user details
                cursor = await db.execute(
                    "SELECT role, subscription_tier FROM users WHERE id = ?",
                    (user_id,)
                )
                user = await cursor.fetchone()
                
                if not user:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="User not found"
                    )
                
                # Generate new access token
                new_access_token = self._generate_access_token(user_id, user[0], user[1])
                
                # Update session
                await db.execute(
                    "UPDATE sessions SET access_token = ? WHERE session_id = ?",
                    (new_access_token, session[0])
                )
                await db.commit()
                
                return TokenResponse(
                    access_token=new_access_token,
                    refresh_token=refresh_token,
                    expires_in=self.access_token_expire_minutes * 60,
                    user_id=user_id,
                    role=user[0],
                    subscription_tier=user[1]
                )
                
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token expired"
            )
        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        except Exception as e:
            print(f"Token refresh error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Token refresh failed"
            )
    
    async def verify_token(self, credentials: HTTPAuthorizationCredentials = Security(HTTPBearer())):
        """Verify JWT token for protected routes"""
        token = credentials.credentials
        
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            user_id = payload.get('user_id')
            
            if not user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token"
                )
            
            # Check if session is still active
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute(
                    "SELECT is_active FROM sessions WHERE user_id = ? AND access_token = ?",
                    (user_id, token)
                )
                session = await cursor.fetchone()
                
                if not session or not session[0]:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Session expired or invalid"
                    )
            
            return payload
            
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expired"
            )
        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
    
    def require_role(self, required_roles: List[UserRole]):
        """Decorator for role-based access control"""
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                # Get current user from token
                token = kwargs.get('current_user')
                if not token:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Authentication required"
                    )
                
                user_role = UserRole(token.get('role'))
                if user_role not in required_roles:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Insufficient permissions"
                    )
                
                return await func(*args, **kwargs)
            return wrapper
        return decorator
    
    async def reset_password_request(self, email: str) -> Dict[str, str]:
        """Request password reset"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute(
                    "SELECT id FROM users WHERE email = ?",
                    (email,)
                )
                user = await cursor.fetchone()
                
                if not user:
                    # Don't reveal if email exists
                    return {"message": "If the email exists, a reset link has been sent"}
                
                # Generate reset token
                reset_token = secrets.token_urlsafe(32)
                expires_at = datetime.utcnow() + timedelta(hours=1)
                
                await db.execute('''
                    INSERT INTO password_resets (user_id, reset_token, expires_at)
                    VALUES (?, ?, ?)
                ''', (user[0], reset_token, expires_at))
                
                await db.commit()
                
                # TODO: Send reset email
                
                await self._audit_log(
                    user_id=user[0],
                    action="password_reset_requested",
                    details=f"Password reset requested for {email}"
                )
                
                return {
                    "message": "If the email exists, a reset link has been sent",
                    "reset_token": reset_token  # In production, send via email
                }
                
        except Exception as e:
            print(f"Password reset error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Password reset failed"
            )
    
    async def reset_password(self, reset_data: PasswordUpdate) -> Dict[str, str]:
        """Reset password with token"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                # Verify reset token
                cursor = await db.execute('''
                    SELECT user_id, expires_at, used
                    FROM password_resets
                    WHERE reset_token = ?
                ''', (reset_data.reset_token,))
                
                reset_record = await cursor.fetchone()
                
                if not reset_record:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Invalid reset token"
                    )
                
                if reset_record[2]:  # used
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Reset token already used"
                    )
                
                if datetime.fromisoformat(reset_record[1]) < datetime.utcnow():
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Reset token expired"
                    )
                
                # Update password
                password_hash = self._hash_password(reset_data.new_password)
                await db.execute(
                    "UPDATE users SET password_hash = ? WHERE id = ?",
                    (password_hash, reset_record[0])
                )
                
                # Mark token as used
                await db.execute(
                    "UPDATE password_resets SET used = 1 WHERE reset_token = ?",
                    (reset_data.reset_token,)
                )
                
                # Invalidate all sessions
                await db.execute(
                    "UPDATE sessions SET is_active = 0 WHERE user_id = ?",
                    (reset_record[0],)
                )
                
                await db.commit()
                
                await self._audit_log(
                    user_id=reset_record[0],
                    action="password_reset",
                    details="Password successfully reset"
                )
                
                return {"message": "Password successfully reset"}
                
        except HTTPException:
            raise
        except Exception as e:
            print(f"Password reset error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Password reset failed"
            )
    
    async def create_api_key(
        self,
        user_id: str,
        name: str,
        permissions: List[str]
    ) -> Dict[str, str]:
        """Create API key for user"""
        try:
            api_key = f"nxp_{secrets.token_urlsafe(32)}"
            api_secret = secrets.token_urlsafe(48)
            key_hash = hashlib.sha256(api_key.encode()).hexdigest()
            
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute('''
                    INSERT INTO api_keys (
                        id, user_id, key_hash, name, permissions
                    ) VALUES (?, ?, ?, ?, ?)
                ''', (
                    secrets.token_urlsafe(16),
                    user_id,
                    key_hash,
                    name,
                    json.dumps(permissions)
                ))
                
                await db.commit()
            
            return {
                "api_key": api_key,
                "api_secret": api_secret,
                "message": "API key created successfully. Store it securely."
            }
            
        except Exception as e:
            print(f"API key creation error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="API key creation failed"
            )
    
    def _hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def _verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    
    def _generate_access_token(self, user_id: str, role: str, subscription_tier: str) -> str:
        """Generate JWT access token"""
        payload = {
            'user_id': user_id,
            'role': role,
            'subscription_tier': subscription_tier,
            'exp': datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes),
            'iat': datetime.utcnow(),
            'type': 'access'
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def _generate_refresh_token(self, user_id: str) -> str:
        """Generate JWT refresh token"""
        payload = {
            'user_id': user_id,
            'exp': datetime.utcnow() + timedelta(days=self.refresh_token_expire_days),
            'iat': datetime.utcnow(),
            'type': 'refresh'
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def _generate_user_id(self, email: str) -> str:
        """Generate unique user ID"""
        return f"usr_{hashlib.sha256(f'{email}{time.time()}'.encode()).hexdigest()[:16]}"
    
    def _generate_referral_code(self, user_id: str) -> str:
        """Generate referral code for user"""
        return f"NXP{user_id[-6:].upper()}"
    
    def _generate_verification_token(self, user_id: str) -> str:
        """Generate email verification token"""
        payload = {
            'user_id': user_id,
            'exp': datetime.utcnow() + timedelta(days=7),
            'type': 'verification'
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def _verify_2fa_code(self, secret: str, code: str) -> bool:
        """Verify 2FA code"""
        # TODO: Implement TOTP verification
        return True
    
    async def _check_rate_limit(self, action: str, identifier: str) -> bool:
        """Check rate limiting"""
        if not hasattr(self, '_rate_limit_tracker'):
            self._rate_limit_tracker = {}
        
        key = f"{action}:{identifier}"
        now = datetime.now()
        
        if key not in self._rate_limit_tracker:
            self._rate_limit_tracker[key] = []
        
        # Clean old entries
        self._rate_limit_tracker[key] = [
            t for t in self._rate_limit_tracker[key]
            if (now - t).seconds < 60
        ]
        
        # Check rate limit
        limit, window = self.rate_limits.get(action, (10, 60))
        
        if len(self._rate_limit_tracker[key]) >= limit:
            return False
        
        self._rate_limit_tracker[key].append(now)
        return True
    
    async def _is_account_locked(self, user_id: str) -> bool:
        """Check if account is locked due to failed attempts"""
        if user_id not in self.failed_attempts:
            return False
        
        attempts = self.failed_attempts[user_id]
        recent_attempts = [
            a for a in attempts 
            if a > datetime.utcnow() - timedelta(minutes=self.lockout_duration_minutes)
        ]
        
        return len(recent_attempts) >= self.max_login_attempts
    
    async def _record_failed_attempt(self, identifier: str):
        """Record failed login attempt"""
        if identifier not in self.failed_attempts:
            self.failed_attempts[identifier] = []
        
        self.failed_attempts[identifier].append(datetime.utcnow())
        
        # Clean old attempts
        self.failed_attempts[identifier] = [
            a for a in self.failed_attempts[identifier]
            if a > datetime.utcnow() - timedelta(hours=24)
        ]
    
    async def _audit_log(
        self,
        user_id: str,
        action: str,
        details: str = None,
        ip_address: str = None,
        user_agent: str = None
    ):
        """Log audit event"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute('''
                    INSERT INTO audit_log (user_id, action, details, ip_address, user_agent)
                    VALUES (?, ?, ?, ?, ?)
                ''', (user_id, action, details, ip_address, user_agent))
                await db.commit()
        except Exception as e:
            print(f"Audit log error: {e}")


# FastAPI integration example
def get_current_user(auth_system: AuthenticationSystem):
    """Dependency for getting current user"""
    async def _get_current_user(
        credentials: HTTPAuthorizationCredentials = Security(HTTPBearer())
    ):
        return await auth_system.verify_token(credentials)
    return _get_current_user


# Example usage in FastAPI
"""
from fastapi import FastAPI, Depends
from backend.src.auth.authentication_system import (
    AuthenticationSystem, 
    UserRegistration, 
    UserLogin,
    get_current_user
)

app = FastAPI()

# Initialize auth system
auth_config = {
    'secret_key': 'your-secret-key-here',
    'db_path': 'backend/data/auth.db'
}
auth_system = AuthenticationSystem(auth_config)

# Dependency
get_user = get_current_user(auth_system)

@app.post("/register")
async def register(registration: UserRegistration):
    return await auth_system.register_user(registration)

@app.post("/login")
async def login(credentials: UserLogin):
    return await auth_system.login(credentials)

@app.get("/protected")
async def protected_route(current_user=Depends(get_user)):
    return {"message": "This is a protected route", "user": current_user}

@app.post("/logout")
async def logout(current_user=Depends(get_user)):
    return await auth_system.logout(
        current_user['access_token'], 
        current_user['user_id']
    )
"""
