"""
models.py
Product and Transaction class hierarchy for the inventory-sales-tracker.
"""

from datetime import datetime
from typing import Optional


class ValidationError(Exception):
    """Raised when product or transaction data fails validation rules."""
    pass


class InsufficientStockError(Exception):
    """Raised when a sale quantity exceeds available inventory."""
    pass


class Product:
    """Represents a product in inventory with business rule enforcement."""

    def __init__(
        self,
        sku: str,
        name: str,
        category: str,
        unit_price: float,
        quantity: int = 0,
        low_stock_threshold: int = 5,
        active: bool = True,
    ):
        self.sku = self._normalize_sku(sku)
        self.name = name.strip()
        self.category = category.strip()
        self.unit_price = float(unit_price)
        self.quantity = int(quantity)
        self.low_stock_threshold = int(low_stock_threshold)
        self.active = bool(active)
        self.validate()

    @staticmethod
    def _normalize_sku(sku: str) -> str:
        return sku.strip().upper()

    def validate(self) -> None:
        if not self.sku:
            raise ValidationError("SKU cannot be empty.")
        if not self.name:
            raise ValidationError("Product name cannot be empty.")
        if not self.category:
            raise ValidationError("Category cannot be empty.")
        if self.unit_price <= 0:
            raise ValidationError("Unit price must be positive.")
        if self.quantity < 0:
            raise ValidationError("Quantity cannot be negative.")
        if self.low_stock_threshold < 0:
            raise ValidationError("Low-stock threshold cannot be negative.")

    def is_low_stock(self) -> bool:
        return self.active and self.quantity <= self.low_stock_threshold

    def restock(self, quantity: int) -> None:
        if quantity <= 0:
            raise ValidationError("Restock quantity must be positive.")
        self.quantity += quantity

    def sell(self, quantity: int) -> float:
        if quantity <= 0:
            raise ValidationError("Sale quantity must be positive.")
        if quantity > self.quantity:
            raise InsufficientStockError(
                f"Cannot sell {quantity} of {self.sku}; only {self.quantity} available."
            )
        self.quantity -= quantity
        return round(self.unit_price * quantity, 2)

    def update(
        self,
        name: Optional[str] = None,
        category: Optional[str] = None,
        unit_price: Optional[float] = None,
        low_stock_threshold: Optional[int] = None,
        active: Optional[bool] = None,
    ) -> None:
        if name is not None:
            self.name = name.strip()
        if category is not None:
            self.category = category.strip()
        if unit_price is not None:
            self.unit_price = float(unit_price)
        if low_stock_threshold is not None:
            self.low_stock_threshold = int(low_stock_threshold)
        if active is not None:
            self.active = bool(active)
        self.validate()

    def to_dict(self) -> dict:
        return {
            "sku": self.sku,
            "name": self.name,
            "category": self.category,
            "unit_price": self.unit_price,
            "quantity": self.quantity,
            "low_stock_threshold": self.low_stock_threshold,
            "active": self.active,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Product":
        return cls(
            sku=data["sku"],
            name=data["name"],
            category=data["category"],
            unit_price=data["unit_price"],
            quantity=data.get("quantity", 0),
            low_stock_threshold=data.get("low_stock_threshold", 5),
            active=data.get("active", True),
        )

    def __str__(self) -> str:
        status = "Active" if self.active else "Inactive"
        low = " [LOW STOCK]" if self.is_low_stock() else ""
        return (
            f"{self.sku:12} | {self.name:25} | {self.category:15} | "
            f"${self.unit_price:8.2f} | Qty: {self.quantity:5} | {status}{low}"
        )


class Transaction:
    """Base class for inventory transactions (Sale, Restock)."""

    def __init__(self, product: Product, quantity: int, timestamp: Optional[datetime] = None):
        if quantity <= 0:
            raise ValidationError("Transaction quantity must be positive.")
        self.transaction_id = id(self)  # simple unique-ish id for demo
        self.product_sku = product.sku
        self.product_name = product.name
        self.quantity = quantity
        self.timestamp = timestamp or datetime.now()

    def display_line(self) -> str:
        """Polymorphic method overridden by subclasses."""
        return f"{self.timestamp.strftime('%Y-%m-%d %H:%M')} | {self.product_sku} | Qty: {self.quantity}"

    def to_dict(self) -> dict:
        return {
            "type": self.__class__.__name__,
            "transaction_id": self.transaction_id,
            "product_sku": self.product_sku,
            "product_name": self.product_name,
            "quantity": self.quantity,
            "timestamp": self.timestamp.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict, product: Optional[Product] = None) -> "Transaction":
        # Factory handled in storage or inventory
        raise NotImplementedError("Use subclass from_dict or factory")


class Sale(Transaction):
    def __init__(self, product: Product, quantity: int, timestamp: Optional[datetime] = None):
        super().__init__(product, quantity, timestamp)
        self.unit_price = product.unit_price
        self.subtotal = product.sell(quantity)  # mutates product and returns subtotal

    def display_line(self) -> str:
        return (
            f"{self.timestamp.strftime('%Y-%m-%d %H:%M')} | SALE     | {self.product_sku:12} | "
            f"{self.product_name:25} | Qty: {self.quantity:4} | ${self.subtotal:8.2f}"
        )

    def to_dict(self) -> dict:
        d = super().to_dict()
        d["unit_price"] = self.unit_price
        d["subtotal"] = self.subtotal
        return d

    @classmethod
    def from_dict(cls, data: dict) -> "Sale":
        # Reconstruct without re-selling (used for loading)
        sale = object.__new__(cls)
        sale.transaction_id = data["transaction_id"]
        sale.product_sku = data["product_sku"]
        sale.product_name = data["product_name"]
        sale.quantity = data["quantity"]
        sale.timestamp = datetime.fromisoformat(data["timestamp"])
        sale.unit_price = data["unit_price"]
        sale.subtotal = data["subtotal"]
        return sale


class Restock(Transaction):
    def __init__(self, product: Product, quantity: int, timestamp: Optional[datetime] = None):
        super().__init__(product, quantity, timestamp)
        product.restock(quantity)

    def display_line(self) -> str:
        return (
            f"{self.timestamp.strftime('%Y-%m-%d %H:%M')} | RESTOCK  | {self.product_sku:12} | "
            f"{self.product_name:25} | Qty: {self.quantity:4}"
        )

    def to_dict(self) -> dict:
        return super().to_dict()

    @classmethod
    def from_dict(cls, data: dict) -> "Restock":
        restock = object.__new__(cls)
        restock.transaction_id = data["transaction_id"]
        restock.product_sku = data["product_sku"]
        restock.product_name = data["product_name"]
        restock.quantity = data["quantity"]
        restock.timestamp = datetime.fromisoformat(data["timestamp"])
        return restock
