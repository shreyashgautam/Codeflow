"""
Helper utility functions for CodeFlow.
"""

from datetime import datetime, timedelta
from typing import Optional


def format_date(date_str: str) -> str:
    """
    Format date string for display.
    
    Args:
        date_str: ISO format date string
    
    Returns:
        Formatted date string
    """
    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except:
        return date_str


def get_relative_time(date_str: str) -> str:
    """
    Get relative time description (e.g., "2 days ago").
    
    Args:
        date_str: ISO format date string
    
    Returns:
        Relative time description
    """
    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        now = datetime.now(dt.tzinfo) if dt.tzinfo else datetime.now()
        diff = now - dt
        
        if diff.days > 365:
            years = diff.days // 365
            return f"{years} year{'s' if years > 1 else ''} ago"
        elif diff.days > 30:
            months = diff.days // 30
            return f"{months} month{'s' if months > 1 else ''} ago"
        elif diff.days > 0:
            return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours > 1 else ''} ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
        else:
            return "just now"
    except:
        return "unknown"


def format_number(num: int) -> str:
    """
    Format number with commas for readability.
    
    Args:
        num: Integer number
    
    Returns:
        Formatted string
    """
    return f"{num:,}"


def parse_time_window(window_str: str) -> Optional[timedelta]:
    """
    Parse time window string (e.g., "3m" for 3 months, "1y" for 1 year).
    
    Args:
        window_str: Time window string (e.g., "3m", "6m", "1y", "2w")
    
    Returns:
        timedelta object or None if invalid
    """
    if not window_str:
        return None
    
    try:
        # Extract number and unit
        unit = window_str[-1].lower()
        value = int(window_str[:-1])
        
        if unit == 'd':
            return timedelta(days=value)
        elif unit == 'w':
            return timedelta(weeks=value)
        elif unit == 'm':
            return timedelta(days=value * 30)  # Approximate
        elif unit == 'y':
            return timedelta(days=value * 365)  # Approximate
        else:
            return None
    except:
        return None


def truncate_string(s: str, max_length: int = 50) -> str:
    """
    Truncate string to maximum length with ellipsis.
    
    Args:
        s: String to truncate
        max_length: Maximum length
    
    Returns:
        Truncated string
    """
    if len(s) <= max_length:
        return s
    return s[:max_length-3] + "..."
