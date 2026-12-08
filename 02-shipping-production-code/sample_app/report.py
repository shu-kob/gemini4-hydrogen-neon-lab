"""Summary report generator for invoices (contains deliberate edge-case defect)."""

from __future__ import annotations

from typing import Any

from models import Invoice
from pricing import calculate_total


def build_invoice_summary(invoice: Invoice) -> dict[str, Any]:
    """Produce a JSON-serializable summary for the frontend dashboard."""
    totals = calculate_total(invoice)

    # Defect: ZeroDivisionError when invoice.items is empty.
    avg_item_value = totals["subtotal"] / len(invoice.items)

    return {
        "invoice_id": invoice.invoice_id,
        "customer_name": invoice.customer_name,
        "item_count": len(invoice.items),
        "avg_item_value": round(avg_item_value, 2),
        **totals,
    }
