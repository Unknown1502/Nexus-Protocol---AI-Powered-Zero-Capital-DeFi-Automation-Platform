"""
Wallet Integration API Endpoints
Handles wallet connection, profit tracking, and real trading
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, List, Optional
import logging
from datetime import datetime

from ..arbitrage.wallet_integration import wallet_integration
from ..auth.authentication_system import get_current_user

logger = logging.getLogger(__name__)

# Create router
wallet_router = APIRouter(prefix="/api/wallet", tags=["wallet"])

# Pydantic models
class WalletRegistration(BaseModel):
    wallet_address: str
    network: str = "ethereum"

class TradeExecution(BaseModel):
    opportunity_id: str
    amount: float
    slippage_tolerance: float = 0.005

class WithdrawalRequest(BaseModel):
    amount: float
    destination_address: Optional[str] = None

class TradingModeUpdate(BaseModel):
    mode: str  # "DEMO" or "LIVE"

# Endpoints

@wallet_router.post("/register")
async def register_wallet(
    registration: WalletRegistration,
    current_user: dict = Depends(get_current_user)
):
    """Register user's wallet address"""
    try:
        user_id = current_user.get('user_id', 'anonymous')
        
        success = wallet_integration.register_user_wallet(
            user_id, 
            registration.wallet_address
        )
        
        if success:
            # Get wallet balance
            balance = await wallet_integration.get_wallet_balance(
                registration.wallet_address
            )
            
            return {
                "success": True,
                "message": "Wallet registered successfully",
                "wallet_address": registration.wallet_address,
                "balance": balance,
                "user_id": user_id
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to register wallet")
            
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error registering wallet: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@wallet_router.get("/balance/{wallet_address}")
async def get_wallet_balance(wallet_address: str):
    """Get wallet balance for ETH and tokens"""
    try:
        balance = await wallet_integration.get_wallet_balance(wallet_address)
        return {
            "success": True,
            "wallet_address": wallet_address,
            "balance": balance,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting wallet balance: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@wallet_router.get("/profits")
async def get_user_profits(current_user: dict = Depends(get_current_user)):
    """Get user's profit summary"""
    try:
        user_id = current_user.get('user_id', 'anonymous')
        profits = wallet_integration.get_user_profits(user_id)
        
        return {
            "success": True,
            "user_id": user_id,
            "profits": profits,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting user profits: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@wallet_router.post("/execute")
async def execute_real_trade(
    trade: TradeExecution,
    current_user: dict = Depends(get_current_user)
):
    """Execute real arbitrage trade"""
    try:
        user_id = current_user.get('user_id', 'anonymous')
        
        # Create opportunity object from trade request
        opportunity = {
            'id': trade.opportunity_id,
            'volume': trade.amount,
            'profit': trade.amount * 0.02,  # Estimated 2% profit
            'pair': 'ETH/USDT',  # Would be dynamic
            'buy_exchange': 'Binance',
            'sell_exchange': 'Coinbase'
        }
        
        result = await wallet_integration.execute_real_arbitrage(
            user_id, opportunity
        )
        
        return {
            "success": result['success'],
            "result": result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error executing real trade: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@wallet_router.post("/withdraw")
async def withdraw_profits(
    withdrawal: WithdrawalRequest,
    current_user: dict = Depends(get_current_user)
):
    """Withdraw profits to user wallet"""
    try:
        user_id = current_user.get('user_id', 'anonymous')
        
        result = await wallet_integration.withdraw_profits(
            user_id, withdrawal.amount
        )
        
        return {
            "success": result['success'],
            "result": result,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error withdrawing profits: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@wallet_router.post("/trading-mode")
async def set_trading_mode(
    mode_update: TradingModeUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Set trading mode (DEMO or LIVE)"""
    try:
        wallet_integration.set_trading_mode(mode_update.mode)
        
        return {
            "success": True,
            "mode": mode_update.mode,
            "message": f"Trading mode set to {mode_update.mode}",
            "timestamp": datetime.now().isoformat()
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error setting trading mode: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@wallet_router.get("/status")
async def get_wallet_system_status():
    """Get wallet integration system status"""
    try:
        status = wallet_integration.get_system_status()
        
        return {
            "success": True,
            "status": status,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting wallet system status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@wallet_router.get("/transactions")
async def get_user_transactions(current_user: dict = Depends(get_current_user)):
    """Get user's transaction history"""
    try:
        user_id = current_user.get('user_id', 'anonymous')
        profits = wallet_integration.get_user_profits(user_id)
        
        transactions = profits.get('transactions', [])
        
        return {
            "success": True,
            "user_id": user_id,
            "transactions": transactions,
            "count": len(transactions),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting user transactions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@wallet_router.post("/simulate-profit")
async def simulate_profit_generation(current_user: dict = Depends(get_current_user)):
    """Simulate profit generation for demo purposes"""
    try:
        user_id = current_user.get('user_id', 'anonymous')
        
        # Simulate a profitable arbitrage trade
        fake_opportunity = {
            'pair': 'ETH/USDT',
            'buy_exchange': 'Binance',
            'sell_exchange': 'Coinbase',
            'spread': 1.5,
            'volume': 1000,
            'profit': 15.0  # $15 profit
        }
        
        # Record the simulated profit
        wallet_integration._record_profit(user_id, 15.0, fake_opportunity)
        
        return {
            "success": True,
            "message": "Simulated $15 profit added to your account",
            "profit_added": 15.0,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error simulating profit: {e}")
        raise HTTPException(status_code=500, detail=str(e))
