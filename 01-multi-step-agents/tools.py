"""Mock external APIs for the multi-step enterprise order-triage agent."""

from __future__ import annotations

from typing import Any

# Deterministic mock datasets designed to trigger multi-step conditional branching:
# - ORD-9042 has a partial shortage in the primary Tokyo warehouse (0 units)
#   while Osaka holds 5 units.
# - CUST-401 is a Platinum SLA enterprise customer (>24h delay triggers automatic
#   account manager escalation, fee waiver, and 10% service credit).

_ORDERS: dict[str, dict[str, Any]] = {
    "ORD-9042": {
        "order_id": "ORD-9042",
        "customer_id": "CUST-401",
        "sku": "SKU-GPU-01",
        "ordered_qty": 4,
        "shipped_qty": 2,
        "missing_qty": 2,
        "primary_warehouse": "tokyo-dc",
        "delay_hours": 30,
        "order_value_usd": 12000,
        "status": "PARTIALLY_DELAYED",
    },
    "ORD-9100": {
        "order_id": "ORD-9100",
        "customer_id": "CUST-205",
        "sku": "SKU-SSD-04",
        "ordered_qty": 10,
        "shipped_qty": 10,
        "missing_qty": 0,
        "primary_warehouse": "tokyo-dc",
        "delay_hours": 6,
        "order_value_usd": 1500,
        "status": "IN_TRANSIT",
    },
}

_INVENTORY: dict[str, dict[str, Any]] = {
    "SKU-GPU-01": {
        "sku": "SKU-GPU-01",
        "warehouses": {
            "tokyo-dc": {"available": 0, "restock_eta_hours": 72},
            "osaka-dc": {"available": 5, "expedite_transit_hours": 12},
        },
    },
    "SKU-SSD-04": {
        "sku": "SKU-SSD-04",
        "warehouses": {
            "tokyo-dc": {"available": 42, "restock_eta_hours": 0},
            "osaka-dc": {"available": 18, "expedite_transit_hours": 12},
        },
    },
}

_CUSTOMERS: dict[str, dict[str, Any]] = {
    "CUST-401": {
        "customer_id": "CUST-401",
        "company": "Kuroshio Robotics KK",
        "sla_tier": "Platinum",
        "account_manager": "am-enterprise-east@example.com",
        "annual_contract_usd": 450000,
    },
    "CUST-205": {
        "customer_id": "CUST-205",
        "company": "Seto Analytics Inc.",
        "sla_tier": "Standard",
        "account_manager": None,
        "annual_contract_usd": 24000,
    },
}

_POLICIES: dict[str, dict[str, Any]] = {
    "Platinum": {
        "sla_tier": "Platinum",
        "max_delay_before_escalation_hours": 24,
        "expedite_split_shipment_approved": True,
        "expedite_fee_waived": True,
        "credit_percent_if_delayed_over_24h": 10,
        "requires_account_manager_escalation": True,
    },
    "Standard": {
        "sla_tier": "Standard",
        "max_delay_before_escalation_hours": 72,
        "expedite_split_shipment_approved": False,
        "expedite_fee_waived": False,
        "credit_percent_if_delayed_over_24h": 0,
        "requires_account_manager_escalation": False,
    },
}


def get_order_status(order_id: str) -> dict[str, Any]:
    """Retrieve current fulfillment status, delay hours, and missing quantities for an order."""
    order = _ORDERS.get(order_id)
    if not order:
        return {"error": f"Order {order_id} not found."}
    return order


def check_inventory(sku: str) -> dict[str, Any]:
    """Check real-time stock availability and transit times across regional warehouses for a SKU."""
    stock = _INVENTORY.get(sku)
    if not stock:
        return {"error": f"SKU {sku} not found."}
    return stock


def get_customer_sla(customer_id: str) -> dict[str, Any]:
    """Look up customer SLA tier, contract size, and assigned account manager."""
    customer = _CUSTOMERS.get(customer_id)
    if not customer:
        return {"error": f"Customer {customer_id} not found."}
    return customer


def get_compensation_policy(sla_tier: str) -> dict[str, Any]:
    """Return approved remediation rules (expedite shipping, credits, escalation) for an SLA tier."""
    policy = _POLICIES.get(sla_tier)
    if not policy:
        return {"error": f"Unknown SLA tier: {sla_tier}"}
    return policy


ALL_TOOLS = [
    get_order_status,
    check_inventory,
    get_customer_sla,
    get_compensation_policy,
]

TOOL_REGISTRY = {fn.__name__: fn for fn in ALL_TOOLS}
