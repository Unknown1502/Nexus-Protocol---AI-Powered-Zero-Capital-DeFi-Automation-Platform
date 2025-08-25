"""
Flash Loans Module
Zero-capital arbitrage execution with flash loans
"""

from .flash_loan_executor import FlashLoanExecutor, FlashLoanOpportunity, FlashLoanResult

__all__ = [
    'FlashLoanExecutor',
    'FlashLoanOpportunity',
    'FlashLoanResult'
]

__version__ = '1.0.0'
