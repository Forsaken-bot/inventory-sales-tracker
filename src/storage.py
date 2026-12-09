"""
storage.py
JSON persistence for products and transactions.
"""

import json
import os
from pathlib import Path
from typing import Optional
from .inventory import Inventory


DATA_DIR = Path(__file__).parent.parent / "data"
PRODUCTS_FILE = DATA_DIR / "products.json"
TRANSACTIONS_FILE = DATA_DIR / "transactions.json"


def ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def save_inventory(inv: Inventory) -> None:
    ensure_data_dir()
    data = inv.to_dict()
    # Separate for clarity (though combined is also fine)
    with open(PRODUCTS_FILE, "w", encoding="utf-8") as f:
        json.dump({"products": data["products"]}, f, indent=2)
    with open(TRANSACTIONS_FILE, "w", encoding="utf-8") as f:
        json.dump({"transactions": data["transactions"]}, f, indent=2)


def load_inventory() -> Inventory:
    inv = Inventory()
    ensure_data_dir()
    products_data = {"products": []}
    transactions_data = {"transactions": []}

    if PRODUCTS_FILE.exists():
        try:
            with open(PRODUCTS_FILE, "r", encoding="utf-8") as f:
                products_data = json.load(f)
        except json.JSONDecodeError as e:
            print(f"Warning: products.json is malformed ({e}). Starting with empty products.")
            products_data = {"products": []}

    if TRANSACTIONS_FILE.exists():
        try:
            with open(TRANSACTIONS_FILE, "r", encoding="utf-8") as f:
                transactions_data = json.load(f)
        except json.JSONDecodeError as e:
            print(f"Warning: transactions.json is malformed ({e}). Starting with empty transactions.")
            transactions_data = {"transactions": []}

    inv.load_from_dict({
        "products": products_data.get("products", []),
        "transactions": transactions_data.get("transactions", []),
    })
    return inv
