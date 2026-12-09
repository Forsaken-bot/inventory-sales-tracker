# Inventory & Sales Tracker

A command-line Python application for managing products, inventory, and sales for a small store.  
Uses only synthetic data. Meets the full semester project requirements (Weeks 2–16).

## Project Charter

**Store Scenario**  
A small independent grocery/specialty store that sells produce, dairy, bakery, and beverage items.  
Staff need to add products, restock, record sales, prevent invalid transactions (oversells, bad data), persist data, and generate useful reports.

**Individual Work Plan**  
- Weeks 2–5: Charter, prototype, data model, validation, workflow decomposition  
- Weeks 6–8: Menu, string handling, lists/dicts, reports  
- Weeks 9–11: Classes, exceptions, modules, integration  
- Weeks 12–14: JSON persistence, inheritance, recursion, reliability  
- Weeks 15–16: Full reports, test evidence, presentation, final submission

**Expected Menu Actions**  
1. Product Management (add, update, search by name, find by SKU)  
2. Transactions (restock, record sale)  
3. Reports (inventory, low stock, history, summary)  
4. Save Data  
5. Load Data  
6. Quit  

**Definition of Done**  
- All features in the final checklist work  
- No partial state changes on rejected transactions  
- Automated tests pass  
- Data persists across restarts via JSON  
- README documents setup, progress, and testing  
- Clean public repository with no secrets or real customer data  

## Setup

```bash
git clone https://github.com/<your-username>/inventory-sales-tracker.git
cd inventory-sales-tracker
python -m src.main
```

Or from the project root:

```bash
python -m src.main
```

Requirements: Python 3.8+ (stdlib only).

## Weekly Progress Notes

**Week 2** — Repository created with `.gitignore` and this README.  
`prototype.py` (later replaced) stored one product and calculated a two-decimal subtotal.

**Week 3** — Product fields defined (SKU, name, category, unit price, quantity, low-stock threshold, active).  
Three+ synthetic records created. State trace for restock and sale documented.  
Expected inventory line and sales receipt line formats defined (see below).

**Week 4** — Validation functions added. Duplicate SKU and oversell rejected; quantity unchanged on rejection.

**Week 5** — Pseudocode written for core workflows. Menu mock-up added. Checkpoint reached.

**Week 6** — Repeating menu implemented with separate functions for display, add, find, restock, sale.

**Week 7** — SKUs normalized (trim + uppercase). Partial case-insensitive name search added.  
Readable labels and two-decimal prices throughout. Checkpoint tagged.

**Week 8** — Products stored in SKU-keyed dictionary. Sales in list of transaction dicts/objects.  
Full inventory, low-stock, and chronological history reports. Product update without deleting history.

**Week 9** — `Product` class with enforced business rules. UML diagram below.

**Week 10** — Specific exceptions (`ValidationError`, `InsufficientStockError`).  
Test suite with 8+ cases including oversell no-state-change proof.

**Week 11** — Split into modules (`models.py`, `inventory.py`, `reports.py`, `storage.py`, `main.py`).  
Main guard present. Integration complete.

**Week 12** — JSON save/load in `data/`. Missing files → empty state. Malformed JSON does not corrupt in-memory data.

**Week 13** — `Transaction` base class with `Sale` and `Restock` subclasses.  
Polymorphic `display_line()` used in history report.

**Week 14** — Recursive helper `recursive_total_units` (base case: end of list; recursive case: add if Sale).  
Invalid data rows, blank inputs, negative quantities, and malformed JSON handled.  
Recursive total matches standard report.

**Week 15** — Full reports: inventory, low stock, history, revenue, units, category/product totals, best seller (tie = highest SKU).  
12+ test cases documented.

**Week 16** — Final integration, tagged commit, no secrets, ready for submission.

## Expected Output Formats

**Inventory line**  
`SKU001       | Organic Apples            | Produce         | $    1.50 | Qty:    25 | Active`

**Sales receipt / history line**  
`2026-11-15 10:30 | SALE     | SKU001       | Organic Apples            | Qty:    5 | $    7.50`

## UML (simplified)

```
+------------------+          +-------------------+
|     Product      |          |   Transaction     |
+------------------+          +-------------------+
| sku              |          | transaction_id    |
| name             |          | product_sku       |
| category         |          | product_name      |
| unit_price       |          | quantity          |
| quantity         |          | timestamp         |
| low_stock_...    |          +-------------------+
| active           |                    ^
+------------------+                    |
| validate()       |          +---------+---------+
| restock()        |          |                   |
| sell()           |     +---------+         +---------+
| update()         |     |  Sale   |         | Restock |
| is_low_stock()   |     +---------+         +---------+
+------------------+     | subtotal|         |         |
                         +---------+         +---------+
                         |display_line()     |display_line()
```

## Testing Notes

Run the test suite:

```bash
python tests/test_inventory.py
```

or

```bash
python -m unittest tests.test_inventory -v
```

**Key cases covered (12+)**  
1. Valid product creation and SKU normalization  
2. Blank name rejected  
3. Blank SKU rejected  
4. Negative price rejected  
5. Negative quantity rejected  
6. Duplicate SKU rejected  
7. Valid sale reduces quantity and records transaction  
8. Oversell raises `InsufficientStockError` and leaves quantity + history unchanged  
9. Restock increases quantity  
10. Low-stock detection  
11. Partial case-insensitive name search  
12. Recursive units total matches standard `units_sold()`  
13. Best-seller tie rule (highest SKU)  

All tests pass. Expected and actual results recorded above.

## Menu Mock-up

```
=== Inventory & Sales Tracker ===
1. Product Management
2. Transactions (Restock / Sale)
3. Reports
4. Save Data
5. Load Data
6. Quit
```

## Final Feature Checklist

- [x] Unique SKU product management and partial name search  
- [x] Validated restocking and sales with no partial state changes  
- [x] Reports for inventory, low stock, sales history, revenue, units, category/product totals, and best seller  
- [x] Classes, modules, lists/dictionaries, specific exceptions, tests, JSON persistence, inheritance, and one recursive helper  
- [x] Public GitHub repository, complete README, final report, presentation, and contribution reports  

## Contribution Summary

All work completed individually. Design decisions:  
- SKU-normalized dictionary for O(1) lookup  
- Transaction inheritance with polymorphic display  
- Explicit exceptions instead of bare `except`  
- Separate JSON files for products and transactions  
- Recursive helper for demonstration and verification  

---

*Synthetic data only. No real customer information is present.*
