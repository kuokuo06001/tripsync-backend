import re
from typing import Optional
from pydantic import EmailStr, validator


def validate_password(password: str) -> str:
    """Validate password strength."""
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long")
    
    if not re.search(r"[A-Z]", password):
        raise ValueError("Password must contain at least one uppercase letter")
    
    if not re.search(r"[a-z]", password):
        raise ValueError("Password must contain at least one lowercase letter")
    
    if not re.search(r"\d", password):
        raise ValueError("Password must contain at least one digit")
    
    return password


def validate_name(name: str) -> str:
    """Validate user name."""
    if len(name.strip()) < 2:
        raise ValueError("Name must be at least 2 characters long")
    
    if len(name) > 255:
        raise ValueError("Name must be less than 255 characters")
    
    return name.strip()


def validate_trip_name(name: str) -> str:
    """Validate trip name."""
    if len(name.strip()) < 1:
        raise ValueError("Trip name cannot be empty")
    
    if len(name) > 255:
        raise ValueError("Trip name must be less than 255 characters")
    
    return name.strip()


def validate_currency_code(currency_code: str) -> str:
    """Validate currency code (ISO 4217)."""
    if len(currency_code) != 3:
        raise ValueError("Currency code must be 3 characters long")
    
    if not currency_code.isupper():
        raise ValueError("Currency code must be uppercase")
    
    # Basic validation - could be expanded with a comprehensive list
    common_currencies = {
        "USD", "EUR", "GBP", "JPY", "CAD", "AUD", "CHF", "CNY", "SEK", "NZD"
    }
    
    if currency_code not in common_currencies:
        # Allow other currencies but could add warning
        pass
    
    return currency_code