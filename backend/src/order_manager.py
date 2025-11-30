"""Order management module for E-commerce Agent"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import List
import catalog

# In-memory orders storage
ORDERS: List[dict] = []

# Orders file path
ORDERS_FILE = Path(__file__).parent.parent / "orders.json"


def load_orders() -> None:
    """Load orders from JSON file if it exists."""
    global ORDERS
    if ORDERS_FILE.exists():
        try:
            with open(ORDERS_FILE, "r") as f:
                ORDERS = json.load(f)
        except Exception as e:
            print(f"Error loading orders: {e}")
            ORDERS = []
    else:
        ORDERS = []


def save_orders() -> None:
    """Save orders to JSON file."""
    try:
        with open(ORDERS_FILE, "w") as f:
            json.dump(ORDERS, f, indent=2)
    except Exception as e:
        print(f"Error saving orders: {e}")


def create_order(line_items: List[dict]) -> dict:
    """
    Create a new order from line items.
    
    Args:
        line_items: List of dicts with 'product_id' and 'quantity' keys
            Example: [{"product_id": "mug-001", "quantity": 2}]
    
    Returns:
        Order dictionary with id, items, total, currency, and created_at
    """
    if not line_items:
        raise ValueError("Cannot create order with empty line items")
    
    # Generate order ID
    order_id = f"order-{len(ORDERS) + 1:04d}"
    
    # Process line items and calculate total
    order_items = []
    total = 0
    currency = "INR"
    
    for item in line_items:
        product_id = item.get("product_id")
        quantity = item.get("quantity", 1)
        
        # Get product details
        product = catalog.get_product_by_id(product_id)
        if not product:
            raise ValueError(f"Product not found: {product_id}")
        
        # Add to order items
        order_items.append({
            "product_id": product_id,
            "product_name": product["name"],
            "quantity": quantity,
            "unit_price": product["price"],
            "total_price": product["price"] * quantity,
        })
        
        total += product["price"] * quantity
        currency = product["currency"]
    
    # Create order object
    order = {
        "id": order_id,
        "items": order_items,
        "total": total,
        "currency": currency,
        "created_at": datetime.now().isoformat(),
    }
    
    # Add to orders list and save
    ORDERS.append(order)
    save_orders()
    
    return order


def get_last_order() -> dict | None:
    """
    Get the most recent order.
    
    Returns:
        Most recent order dict or None if no orders exist
    """
    if not ORDERS:
        return None
    return ORDERS[-1].copy()


def get_all_orders() -> List[dict]:
    """
    Get all orders.
    
    Returns:
        List of all orders
    """
    return ORDERS.copy()


# Load existing orders on module import
load_orders()
