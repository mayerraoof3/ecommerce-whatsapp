"""The 10 tools the Gemini agent can call.

Each function is a thin wrapper over one backend endpoint. Gemini reads the
type hints and docstrings to build the tool schema, so keep them accurate.
Errors are returned as {"error": ...} (never raised) so the agent can explain
the problem to the customer instead of crashing.
"""

import os

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/")
TIMEOUT = 10


def _call(method: str, path: str, **kwargs) -> dict:
    """Send an HTTP request to the backend and always return a dict."""
    try:
        response = requests.request(method, f"{BASE_URL}{path}", timeout=TIMEOUT, **kwargs)
    except requests.RequestException as exc:
        return {"error": f"Backend unreachable: {exc}"}

    try:
        data = response.json()
    except ValueError:
        data = {"raw": response.text}

    if not response.ok:
        detail = data.get("detail") if isinstance(data, dict) else data
        return {"error": detail or f"HTTP {response.status_code}", "status_code": response.status_code}

    return data if isinstance(data, dict) else {"result": data}


# 01 ---------------------------------------------------------------------------
def list_categories() -> dict:
    """List all store categories (id, name, description)."""
    return _call("GET", "/categories")


# 02 ---------------------------------------------------------------------------
def search_products(keyword: str = "", category_id: int = 0, in_stock_only: bool = False) -> dict:
    """Search products by name and/or category. Returns id, name, price and current stock.

    Args:
        keyword: Part of the product name, in ENGLISH (e.g. "keyboard", "mouse").
            Leave empty to list every product.
        category_id: Category id to filter by. Use 0 for all categories.
        in_stock_only: If True, return only products that have stock left.
    """
    params: dict = {"in_stock_only": in_stock_only}
    if keyword:
        params["search"] = keyword
    if category_id:
        params["category_id"] = category_id
    return _call("GET", "/products", params=params)


# 03 ---------------------------------------------------------------------------
def get_product_details(product_id: int) -> dict:
    """Get one product's description, price and remaining stock.

    Args:
        product_id: The product id from search_products.
    """
    return _call("GET", f"/products/{product_id}")


# 04 ---------------------------------------------------------------------------
def get_customer_cart(customer_name: str) -> dict:
    """Show the items in a customer's cart, with line ids, subtotals and the total price.

    Args:
        customer_name: The customer's WhatsApp ID (their phone number).
    """
    return _call("GET", f"/cart/{customer_name}")


# 05 ---------------------------------------------------------------------------
def add_item_to_cart(customer_name: str, product_id: int, quantity: int = 1) -> dict:
    """Add a product to the customer's cart. Fails if there is not enough stock.

    Args:
        customer_name: The customer's WhatsApp ID (their phone number).
        product_id: The product id from search_products.
        quantity: How many units to add (default 1).
    """
    return _call(
        "POST",
        "/cart/items",
        json={"customer_name": customer_name, "product_id": product_id, "quantity": quantity},
    )


# 06 ---------------------------------------------------------------------------
def remove_cart_item(item_id: int) -> dict:
    """Remove one line from the cart.

    Args:
        item_id: The cart LINE id (the "id" field from get_customer_cart),
            not the product id.
    """
    return _call("DELETE", f"/cart/items/{item_id}")


# 07 ---------------------------------------------------------------------------
def clear_customer_cart(customer_name: str) -> dict:
    """Empty the customer's whole cart.

    Args:
        customer_name: The customer's WhatsApp ID (their phone number).
    """
    return _call("DELETE", f"/cart/{customer_name}")


# 08 ---------------------------------------------------------------------------
def checkout_cart(customer_name: str, shipping_address: str) -> dict:
    """Place the order for everything in the cart. Deducts real stock and returns the order id.

    Args:
        customer_name: The customer's WhatsApp ID (their phone number).
        shipping_address: Full delivery address given by the customer.
    """
    return _call(
        "POST",
        "/orders/checkout",
        json={
            "customer_name": customer_name,
            "customer_phone": customer_name,
            "shipping_address": shipping_address,  # ignored by the backend unless you add the column
        },
    )


# 09 ---------------------------------------------------------------------------
def track_order(order_id: int) -> dict:
    """Get an order's status, items and total price.

    Args:
        order_id: The order number.
    """
    return _call("GET", f"/orders/{order_id}")


# 10 ---------------------------------------------------------------------------
def cancel_order(order_id: int) -> dict:
    """Cancel an order and return its items to stock.

    Args:
        order_id: The order number to cancel.
    """
    return _call("PUT", f"/orders/{order_id}/cancel")


ALL_TOOLS = [
    list_categories,
    search_products,
    get_product_details,
    get_customer_cart,
    add_item_to_cart,
    remove_cart_item,
    clear_customer_cart,
    checkout_cart,
    track_order,
    cancel_order,
]
