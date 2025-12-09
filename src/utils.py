"""
Utility functions for the JD-Resume comparison system
"""

import re
from typing import List, Dict, Any
import json


def clean_text(text: str) -> str:
    """
    Clean and normalize text

    Args:
        text: Raw text

    Returns:
        Cleaned text
    """
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,;:()\-\/]', '', text)
    return text.strip()


def extract_email(text: str) -> str:
    """
    Extract email address from text

    Args:
        text: Text containing email

    Returns:
        Email address or empty string
    """
    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    match = re.search(pattern, text)
    return match.group(0) if match else ""


def extract_phone(text: str) -> str:
    """
    Extract phone number from text

    Args:
        text: Text containing phone

    Returns:
        Phone number or empty string
    """
    patterns = [
        r'\+\d{1,3}[-.\s]?\d{3}[-.\s]?\d{4}',
        r'\(\d{3}\)\s*\d{3}[-.\s]?\d{4}',
        r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}'
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0)

    return ""


def calculate_match_percentage(score: float) -> str:
    """
    Convert score to percentage string

    Args:
        score: Score between 0 and 1

    Returns:
        Formatted percentage string
    """
    return f"{score * 100:.1f}%"


def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Truncate text to maximum length

    Args:
        text: Input text
        max_length: Maximum length

    Returns:
        Truncated text with ellipsis if needed
    """
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def format_list_for_display(items: List[str], max_items: int = 5) -> str:
    """
    Format a list for display

    Args:
        items: List of items
        max_items: Maximum items to show

    Returns:
        Formatted string
    """
    if not items:
        return "None"

    if len(items) <= max_items:
        return ", ".join(items)

    shown = ", ".join(items[:max_items])
    remaining = len(items) - max_items
    return f"{shown}, and {remaining} more..."


def pretty_print_json(data: Dict[str, Any]) -> None:
    """
    Pretty print JSON data

    Args:
        data: Dictionary to print
    """
    print(json.dumps(data, indent=2, ensure_ascii=False))


def get_score_color(score: float) -> str:
    """
    Get color code for score (for terminal output)

    Args:
        score: Score between 0 and 1

    Returns:
        ANSI color code
    """
    if score >= 0.8:
        return '\033[92m'  # Green
    elif score >= 0.6:
        return '\033[93m'  # Yellow
    else:
        return '\033[91m'  # Red


def reset_color() -> str:
    """Get ANSI reset code"""
    return '\033[0m'


def create_progress_bar(value: float, width: int = 40) -> str:
    """
    Create a text-based progress bar

    Args:
        value: Value between 0 and 1
        width: Width of the bar in characters

    Returns:
        Progress bar string
    """
    filled = int(value * width)
    bar = "█" * filled + "░" * (width - filled)
    return bar


def parse_years_from_range(text: str) -> tuple:
    """
    Parse year range from text (e.g., "2018-2020" -> (2018, 2020))

    Args:
        text: Text containing year range

    Returns:
        Tuple of (start_year, end_year) or (None, None)
    """
    pattern = r'(\d{4})\s*[-–to]\s*(\d{4}|Present|Current)'
    match = re.search(pattern, text)

    if match:
        start = int(match.group(1))
        end = match.group(2)
        if end.lower() in ['present', 'current']:
            import datetime
            end = datetime.datetime.now().year
        else:
            end = int(end)
        return (start, end)

    return (None, None)


def calculate_years_difference(start_year: int, end_year: int) -> int:
    """
    Calculate difference in years

    Args:
        start_year: Start year
        end_year: End year

    Returns:
        Difference in years
    """
    if start_year and end_year:
        return end_year - start_year
    return 0

