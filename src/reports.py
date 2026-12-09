"""
reports.py
Formatted report generators.
"""

from typing import List
from .inventory import Inventory
from .models import Product, Transaction, Sale


def inventory_report(inv: Inventory) -> str:
    lines = ["=== CURRENT INVENTORY ===", ""]
    products = inv.get_inventory_report()
    if not products:
        lines.append("No products in inventory.")
    else:
        lines.append(f"{'SKU':12} | {'Name':25} | {'Category':15} | {'Price':>8} | {'Qty':>5} | Status")
        lines.append("-" * 90)
        for p in products:
            lines.append(str(p))
    lines.append("")
    return "\n".join(lines)


def low_stock_report(inv: Inventory) -> str:
    lines = ["=== LOW STOCK REPORT ===", ""]
    low = inv.get_low_stock()
    if not low:
        lines.append("No products are currently low on stock.")
    else:
        for p in low:
            lines.append(str(p))
    lines.append("")
    return "\n".join(lines)


def sales_history_report(inv: Inventory) -> str:
    lines = ["=== SALES / TRANSACTION HISTORY ===", ""]
    history = inv.get_sales_history()
    if not history:
        lines.append("No transactions recorded.")
    else:
        for t in history:
            lines.append(t.display_line())
    lines.append("")
    return "\n".join(lines)


def summary_report(inv: Inventory) -> str:
    lines = ["=== SUMMARY REPORT ===", ""]
    lines.append(f"Total Revenue:          ${inv.total_revenue():.2f}")
    lines.append(f"Units Sold:             {inv.units_sold()}")
    lines.append(f"Recursive Units Check:  {inv.recursive_total_units()}")
    best_sku, best_qty = inv.best_selling_product()
    if best_sku:
        lines.append(f"Best-Selling Product:   {best_sku} ({best_qty} units)")
        lines.append("  (Tie rule: highest SKU alphabetically)")
    else:
        lines.append("Best-Selling Product:   None")
    lines.append("")
    lines.append("Sales by Category:")
    by_cat = inv.sales_by_category()
    if by_cat:
        for cat, rev in sorted(by_cat.items()):
            lines.append(f"  {cat:20} ${rev:8.2f}")
    else:
        lines.append("  None")
    lines.append("")
    lines.append("Sales by Product (SKU):")
    by_prod = inv.sales_by_product()
    if by_prod:
        for sku, rev in sorted(by_prod.items()):
            lines.append(f"  {sku:12} ${rev:8.2f}")
    else:
        lines.append("  None")
    lines.append("")
    return "\n".join(lines)
