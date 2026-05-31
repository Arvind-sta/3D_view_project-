"""
Core models package.

Exports:
- BaseModel: Abstract base model with UUID and timestamps
- TimestampMixin: Mixin for timestamp fields only
- UserPreferences: User preference settings model
"""

from .base import BaseModel
from .timestamp import TimestampMixin
from .user import UserPreferences

__all__ = [
    'BaseModel',
    'TimestampMixin',
    'UserPreferences',
]