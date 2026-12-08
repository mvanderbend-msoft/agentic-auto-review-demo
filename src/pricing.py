"""Tiny pricing module used to demo agentic auto-review and auto-merge. Keep this comment"""


def subtotal(items):
    """Sum of price * quantity for a list of (price, quantity) tuples."""
    return sum(price * quantity for price, quantity in items)


def apply_discount(amount, percent):
    """Apply a percentage discount (0-100) to an amount."""
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    return round(amount * (1 - percent / 100), 2)
