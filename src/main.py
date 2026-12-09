"""
main.py
Command-line interface for the inventory-sales-tracker.
"""

import sys
from .inventory import Inventory
from .models import Product, ValidationError, InsufficientStockError
from . import reports
from . import storage


def display_menu() -> None:
    print("\n=== Inventory & Sales Tracker ===")
    print("1. Product Management")
    print("2. Transactions (Restock / Sale)")
    print("3. Reports")
    print("4. Save Data")
    print("5. Load Data")
    print("6. Quit")
    print()


def product_management_menu(inv: Inventory) -> None:
    while True:
        print("\n--- Product Management ---")
        print("a. Add product")
        print("u. Update product")
        print("s. Search by name")
        print("f. Find by SKU")
        print("b. Back to main menu")
        choice = input("Choice: ").strip().lower()
        if choice == "a":
            add_product(inv)
        elif choice == "u":
            update_product(inv)
        elif choice == "s":
            search_products(inv)
        elif choice == "f":
            find_product(inv)
        elif choice == "b":
            break
        else:
            print("Invalid choice.")


def add_product(inv: Inventory) -> None:
    try:
        sku = input("SKU: ").strip()
        name = input("Name: ").strip()
        category = input("Category: ").strip()
        price_str = input("Unit price: ").strip()
        qty_str = input("Initial quantity (default 0): ").strip() or "0"
        thresh_str = input("Low-stock threshold (default 5): ").strip() or "5"
        price = float(price_str)
        qty = int(qty_str)
        thresh = int(thresh_str)
        product = Product(sku, name, category, price, qty, thresh)
        inv.add_product(product)
        print(f"Product {product.sku} added successfully.")
    except (ValidationError, ValueError) as e:
        print(f"Error: {e}")


def update_product(inv: Inventory) -> None:
    sku = input("SKU to update: ").strip()
    product = inv.find_by_sku(sku)
    if not product:
        print("Product not found.")
        return
    print(f"Current: {product}")
    try:
        name = input(f"New name [{product.name}]: ").strip() or None
        category = input(f"New category [{product.category}]: ").strip() or None
        price_in = input(f"New price [{product.unit_price}]: ").strip()
        price = float(price_in) if price_in else None
        thresh_in = input(f"New low-stock threshold [{product.low_stock_threshold}]: ").strip()
        thresh = int(thresh_in) if thresh_in else None
        active_in = input(f"Active (y/n) [{'y' if product.active else 'n'}]: ").strip().lower()
        active = None
        if active_in in ("y", "yes"):
            active = True
        elif active_in in ("n", "no"):
            active = False
        inv.update_product(sku, name=name, category=category, unit_price=price,
                           low_stock_threshold=thresh, active=active)
        print("Product updated.")
    except (ValidationError, ValueError) as e:
        print(f"Error: {e}")


def search_products(inv: Inventory) -> None:
    query = input("Search name (partial, case-insensitive): ").strip()
    results = inv.search_by_name(query)
    if not results:
        print("No matching products.")
    else:
        for p in results:
            print(p)


def find_product(inv: Inventory) -> None:
    sku = input("SKU: ").strip()
    product = inv.find_by_sku(sku)
    if product:
        print(product)
    else:
        print("Product not found.")


def transactions_menu(inv: Inventory) -> None:
    while True:
        print("\n--- Transactions ---")
        print("r. Restock")
        print("s. Record sale")
        print("b. Back to main menu")
        choice = input("Choice: ").strip().lower()
        if choice == "r":
            do_restock(inv)
        elif choice == "s":
            do_sale(inv)
        elif choice == "b":
            break
        else:
            print("Invalid choice.")


def do_restock(inv: Inventory) -> None:
    try:
        sku = input("SKU: ").strip()
        qty = int(input("Quantity to restock: ").strip())
        restock = inv.restock(sku, qty)
        print(f"Restocked {qty} of {restock.product_sku}.")
    except (ValidationError, ValueError, InsufficientStockError) as e:
        print(f"Error: {e}")


def do_sale(inv: Inventory) -> None:
    try:
        sku = input("SKU: ").strip()
        qty = int(input("Quantity to sell: ").strip())
        sale = inv.record_sale(sku, qty)
        print(f"Sale recorded: {sale.quantity} x {sale.product_sku} = ${sale.subtotal:.2f}")
    except (ValidationError, ValueError, InsufficientStockError) as e:
        print(f"Error: {e}")


def reports_menu(inv: Inventory) -> None:
    while True:
        print("\n--- Reports ---")
        print("i. Inventory report")
        print("l. Low-stock report")
        print("h. Sales / transaction history")
        print("s. Summary (revenue, units, best seller, etc.)")
        print("b. Back to main menu")
        choice = input("Choice: ").strip().lower()
        if choice == "i":
            print(reports.inventory_report(inv))
        elif choice == "l":
            print(reports.low_stock_report(inv))
        elif choice == "h":
            print(reports.sales_history_report(inv))
        elif choice == "s":
            print(reports.summary_report(inv))
        elif choice == "b":
            break
        else:
            print("Invalid choice.")


def main() -> None:
    print("Loading data...")
    inv = storage.load_inventory()
    print(f"Loaded {len(inv.products)} products and {len(inv.transactions)} transactions.")

    while True:
        display_menu()
        choice = input("Select option: ").strip()
        if choice == "1":
            product_management_menu(inv)
        elif choice == "2":
            transactions_menu(inv)
        elif choice == "3":
            reports_menu(inv)
        elif choice == "4":
            storage.save_inventory(inv)
            print("Data saved successfully.")
        elif choice == "5":
            inv = storage.load_inventory()
            print(f"Reloaded {len(inv.products)} products and {len(inv.transactions)} transactions.")
        elif choice == "6":
            print("Goodbye.")
            break
        else:
            print("Invalid option. Please choose 1-6.")


if __name__ == "__main__":
    main()
