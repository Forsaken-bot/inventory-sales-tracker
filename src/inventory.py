"""
inventory.py
Core inventory management: products dictionary and transaction list.
"""

from typing import Dict, List, Optional, Tuple
from .models import Product, Transaction, Sale, Restock, ValidationError, InsufficientStockError


class Inventory:
    def __init__(self):
        self.products: Dict[str, Product] = {}
        self.transactions: List[Transaction] = []

    def add_product(self, product: Product) -> None:
        if product.sku in self.products:
            raise ValidationError(f"SKU '{product.sku}' already exists.")
        product.validate()
        self.products[product.sku] = product

    def find_by_sku(self, sku: str) -> Optional[Product]:
        return self.products.get(Product._normalize_sku(sku))

    def search_by_name(self, query: str) -> List[Product]:
        q = query.strip().lower()
        if not q:
            return []
        return [p for p in self.products.values() if q in p.name.lower()]

    def restock(self, sku: str, quantity: int) -> Restock:
        product = self.find_by_sku(sku)
        if not product:
            raise ValidationError(f"SKU '{sku}' not found.")
        if not product.active:
            raise ValidationError(f"Product '{sku}' is inactive.")
        restock = Restock(product, quantity)
        self.transactions.append(restock)
        return restock

    def record_sale(self, sku: str, quantity: int) -> Sale:
        product = self.find_by_sku(sku)
        if not product:
            raise ValidationError(f"SKU '{sku}' not found.")
        if not product.active:
            raise ValidationError(f"Product '{sku}' is inactive.")
        # Sale constructor calls product.sell which validates and mutates
        sale = Sale(product, quantity)
        self.transactions.append(sale)
        return sale

    def update_product(self, sku: str, **kwargs) -> None:
        product = self.find_by_sku(sku)
        if not product:
            raise ValidationError(f"SKU '{sku}' not found.")
        product.update(**kwargs)

    def get_inventory_report(self) -> List[Product]:
        return sorted(self.products.values(), key=lambda p: p.sku)

    def get_low_stock(self) -> List[Product]:
        return [p for p in self.products.values() if p.is_low_stock()]

    def get_sales_history(self) -> List[Transaction]:
        return sorted(self.transactions, key=lambda t: t.timestamp)

    def total_revenue(self) -> float:
        return round(sum(t.subtotal for t in self.transactions if isinstance(t, Sale)), 2)

    def units_sold(self) -> int:
        return sum(t.quantity for t in self.transactions if isinstance(t, Sale))

    def sales_by_category(self) -> Dict[str, float]:
        result: Dict[str, float] = {}
        for t in self.transactions:
            if isinstance(t, Sale):
                prod = self.find_by_sku(t.product_sku)
                cat = prod.category if prod else "Unknown"
                result[cat] = result.get(cat, 0.0) + t.subtotal
        return {k: round(v, 2) for k, v in result.items()}

    def sales_by_product(self) -> Dict[str, float]:
        result: Dict[str, float] = {}
        for t in self.transactions:
            if isinstance(t, Sale):
                result[t.product_sku] = result.get(t.product_sku, 0.0) + t.subtotal
        return {k: round(v, 2) for k, v in result.items()}

    def best_selling_product(self) -> Tuple[Optional[str], int]:
        """Returns (sku, units) of best seller. Tie rule: highest SKU alphabetically."""
        units: Dict[str, int] = {}
        for t in self.transactions:
            if isinstance(t, Sale):
                units[t.product_sku] = units.get(t.product_sku, 0) + t.quantity
        if not units:
            return None, 0
        max_units = max(units.values())
        candidates = [sku for sku, qty in units.items() if qty == max_units]
        return max(candidates), max_units  # highest SKU on tie

    def recursive_total_units(self, transactions: Optional[List[Transaction]] = None, index: int = 0) -> int:
        """
        Recursive helper to total sale quantities.
        Base case: index >= length of list → return 0
        Recursive case: if Sale, add quantity + recurse; else recurse
        """
        txs = transactions if transactions is not None else self.transactions
        if index >= len(txs):
            return 0
        current = txs[index]
        add = current.quantity if isinstance(current, Sale) else 0
        return add + self.recursive_total_units(txs, index + 1)

    def to_dict(self) -> dict:
        return {
            "products": [p.to_dict() for p in self.products.values()],
            "transactions": [t.to_dict() for t in self.transactions],
        }

    def load_from_dict(self, data: dict) -> None:
        self.products.clear()
        self.transactions.clear()
        for pd in data.get("products", []):
            try:
                p = Product.from_dict(pd)
                self.products[p.sku] = p
            except (ValidationError, KeyError, ValueError) as e:
                # Skip malformed product rows
                print(f"Warning: skipping malformed product: {e}")
        for td in data.get("transactions", []):
            try:
                ttype = td.get("type")
                if ttype == "Sale":
                    self.transactions.append(Sale.from_dict(td))
                elif ttype == "Restock":
                    self.transactions.append(Restock.from_dict(td))
            except (KeyError, ValueError, TypeError) as e:
                print(f"Warning: skipping malformed transaction: {e}")
