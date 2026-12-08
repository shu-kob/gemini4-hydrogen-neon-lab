"""Domain models for the sample order-invoicing app (contains deliberate defects)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class OrderItem:
    """Single line item in a customer invoice."""

    sku: str
    quantity: int
    unit_price: float  # Defect: float precision & no validation for negative qty/price


@dataclass
class Invoice:
    """Customer invoice aggregating multiple order items."""

    invoice_id: str
    customer_name: str
    items: list[OrderItem] = field(default_factory=list)
    discount_code: str | None = None  # Defect: case-sensitive lookup mismatch with pricing.py
    tax_rate: float = 0.10
