"""Unit tests exposing the deliberate cross-file defects in sample_app."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from models import Invoice, OrderItem  # noqa: E402
from report import build_invoice_summary  # noqa: E402


class TestSampleApp(unittest.TestCase):
    def test_vip_discount_and_post_discount_tax(self) -> None:
        invoice = Invoice(
            invoice_id="INV-1001",
            customer_name="Acme Cloud",
            items=[
                OrderItem(sku="SKU-A", quantity=2, unit_price=50.0),
                OrderItem(sku="SKU-B", quantity=1, unit_price=100.0),
            ],
            discount_code="VIP20",
            tax_rate=0.10,
        )
        summary = build_invoice_summary(invoice)
        # Subtotal = 200.0, Discount (20%) = 40.0, Taxable = 160.0, Tax (10%) = 16.0, Total = 176.0
        self.assertEqual(summary["subtotal"], 200.0)
        self.assertEqual(summary["discount"], 40.0)
        self.assertEqual(summary["tax"], 16.0)
        self.assertEqual(summary["total"], 176.0)

    def test_empty_invoice_does_not_crash(self) -> None:
        invoice = Invoice(invoice_id="INV-EMPTY", customer_name="Zero Corp", items=[])
        summary = build_invoice_summary(invoice)
        self.assertEqual(summary["item_count"], 0)
        self.assertEqual(summary["avg_item_value"], 0.0)
        self.assertEqual(summary["total"], 0.0)


if __name__ == "__main__":
    unittest.main()
