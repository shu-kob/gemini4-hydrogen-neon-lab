"""Pricing and discount calculation logic (contains deliberate cross-file defects)."""

from __future__ import annotations

from models import Invoice

# Defect: keys are lowercase, while callers pass uppercase codes like "VIP20".
DISCOUNT_RATES: dict[str, float] = {
    "welcome10": 0.10,
    "vip20": 0.20,
}


def calculate_subtotal(invoice: Invoice) -> float:
    """Sum line-item totals across all items in the invoice."""
    # Defect: references `item.price` instead of `item.unit_price` defined in models.py.
    return sum(item.quantity * item.price for item in invoice.items)  # type: ignore[attr-defined]


def calculate_total(invoice: Invoice) -> dict[str, float]:
    """Compute subtotal, discount, tax, and final total.

    Business rule: discount MUST be applied BEFORE tax.
    """
    subtotal = calculate_subtotal(invoice)
    rate = DISCOUNT_RATES.get(invoice.discount_code or "", 0.0)
    discount = subtotal * rate

    # Defect: tax is incorrectly computed on pre-discount subtotal instead of (subtotal - discount).
    tax = subtotal * invoice.tax_rate
    total = subtotal - discount + tax

    return {
        "subtotal": round(subtotal, 2),
        "discount": round(discount, 2),
        "tax": round(tax, 2),
        "total": round(total, 2),
    }
