"""
Tests for inventory-sales-tracker.
Run with: python -m pytest tests/  or  python tests/test_inventory.py
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import unittest
from src.models import Product, Sale, Restock, ValidationError, InsufficientStockError
from src.inventory import Inventory


class TestProductValidation(unittest.TestCase):
    def test_valid_product(self):
        p = Product("sku1", "Test Item", "Category", 2.50, 10)
        self.assertEqual(p.sku, "SKU1")
        self.assertEqual(p.quantity, 10)

    def test_blank_name(self):
        with self.assertRaises(ValidationError):
            Product("SKU1", "   ", "Cat", 1.0)

    def test_blank_sku(self):
        with self.assertRaises(ValidationError):
            Product("   ", "Name", "Cat", 1.0)

    def test_negative_price(self):
        with self.assertRaises(ValidationError):
            Product("SKU1", "Name", "Cat", -1.0)

    def test_negative_quantity(self):
        with self.assertRaises(ValidationError):
            Product("SKU1", "Name", "Cat", 1.0, -5)


class TestInventoryOperations(unittest.TestCase):
    def setUp(self):
        self.inv = Inventory()
        self.p1 = Product("APP001", "Apples", "Produce", 1.25, 20, 5)
        self.inv.add_product(self.p1)

    def test_duplicate_sku(self):
        with self.assertRaises(ValidationError):
            self.inv.add_product(Product("APP001", "Another", "Cat", 1.0))

    def test_valid_sale(self):
        sale = self.inv.record_sale("APP001", 5)
        self.assertEqual(sale.subtotal, 6.25)
        self.assertEqual(self.inv.find_by_sku("APP001").quantity, 15)
        self.assertEqual(len(self.inv.transactions), 1)

    def test_oversell_does_not_change_state(self):
        original_qty = self.inv.find_by_sku("APP001").quantity
        original_tx_count = len(self.inv.transactions)
        with self.assertRaises(InsufficientStockError):
            self.inv.record_sale("APP001", 100)
        self.assertEqual(self.inv.find_by_sku("APP001").quantity, original_qty)
        self.assertEqual(len(self.inv.transactions), original_tx_count)

    def test_restock(self):
        self.inv.restock("APP001", 10)
        self.assertEqual(self.inv.find_by_sku("APP001").quantity, 30)

    def test_low_stock(self):
        self.inv.record_sale("APP001", 16)  # leaves 4
        self.assertTrue(self.inv.find_by_sku("APP001").is_low_stock())

    def test_partial_name_search(self):
        results = self.inv.search_by_name("app")
        self.assertEqual(len(results), 1)
        results = self.inv.search_by_name("APPLE")
        self.assertEqual(len(results), 1)
        results = self.inv.search_by_name("banana")
        self.assertEqual(len(results), 0)

    def test_recursive_total_matches(self):
        self.inv.record_sale("APP001", 3)
        self.inv.record_sale("APP001", 2)
        self.assertEqual(self.inv.units_sold(), self.inv.recursive_total_units())


class TestReportsAndBestSeller(unittest.TestCase):
    def setUp(self):
        self.inv = Inventory()
        self.inv.add_product(Product("A1", "Item A", "Cat1", 10.0, 50))
        self.inv.add_product(Product("B1", "Item B", "Cat1", 5.0, 50))
        self.inv.record_sale("A1", 10)
        self.inv.record_sale("B1", 10)  # tie in units

    def test_best_seller_tie_rule(self):
        sku, qty = self.inv.best_selling_product()
        self.assertEqual(sku, "B1")  # higher SKU on tie
        self.assertEqual(qty, 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
