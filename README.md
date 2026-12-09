# Inventory & Sales Tracker

A command-line Python application for managing products, inventory, and sales for a small store.  
Uses only synthetic data. Meets the full semester project requirements (Weeks 2–16).

**Public Repository:** https://github.com/Forsaken-bot/inventory-sales-tracker  
**Final Commit:** `b75c5a7c0b2dc3695818020d873ddb47ec7d63d8` (main)  
**Final Tag:** `final-submission` (identified on the final commit)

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

## Setup & Run Instructions

```bash
git clone https://github.com/Forsaken-bot/inventory-sales-tracker.git
cd inventory-sales-tracker
python -m src.main
```

Or from the project root:

```bash
python -m src.main
```

Requirements: Python 3.8+ (standard library only — no external packages required).

To run tests:

```bash
python -m unittest tests.test_inventory -v
```

## Weekly Milestone Log

**Week 2** — Repository created with `.gitignore` and this README.  
`prototype.py` stored one product and calculated a two-decimal subtotal.

**Week 3** — Product fields defined (SKU, name, category, unit price, quantity, low-stock threshold, active).  
Three+ synthetic records created. State trace for restock and sale documented.

**Week 4** — Validation functions added. Duplicate SKU and oversell rejected; quantity unchanged on rejection.

**Week 5** — Pseudocode written for core workflows. Menu mock-up added. Checkpoint reached.

**Week 6** — Repeating menu implemented with separate functions for display, add, find, restock, sale.

**Week 7** — SKUs normalized (trim + uppercase). Partial case-insensitive name search added.  
Readable labels and two-decimal prices throughout.

**Week 8** — Products stored in SKU-keyed dictionary. Sales in list of transaction objects.  
Full inventory, low-stock, and chronological history reports. Product update without deleting history.

**Week 9** — `Product` class with enforced business rules.

**Week 10** — Specific exceptions (`ValidationError`, `InsufficientStockError`).  
Test suite with 13 cases including oversell no-state-change proof.

**Week 11** — Split into modules (`models.py`, `inventory.py`, `reports.py`, `storage.py`, `main.py`).  
Main guard present. Integration complete.

**Week 12** — JSON save/load in `data/`. Missing files → empty state. Malformed JSON does not corrupt in-memory data.

**Week 13** — `Transaction` base class with `Sale` and `Restock` subclasses.  
Polymorphic `display_line()` used in history report.

**Week 14** — Recursive helper `recursive_total_units` (base case: end of list; recursive case: add if Sale).  
Invalid data rows, blank inputs, negative quantities, and malformed JSON handled.

**Week 15** — Full reports: inventory, low stock, history, revenue, units, category/product totals, best seller (tie = highest SKU).

**Week 16** — Final integration, final commit identified, no secrets, ready for submission.

## Architecture Notes

- **Products** are stored in a dictionary keyed by normalized (uppercase, trimmed) SKU for O(1) lookup.
- **Transactions** are stored in a chronological list of `Transaction` objects.
- **Inheritance**: `Sale` and `Restock` both extend `Transaction` and override `display_line()` for polymorphic reporting.
- **Persistence**: Separate JSON files (`data/products.json`, `data/transactions.json`) with safe loading (malformed files do not replace valid in-memory data).
- **Validation**: Enforced in the `Product` class and transaction constructors. Rejected actions leave state unchanged.
- **Recursion**: `recursive_total_units` walks the transaction list; base case is index past the end, recursive case adds quantity if the record is a Sale.
- **Modules**: Clear separation of concerns — models, inventory logic, reports, storage, and the CLI entry point.

## Testing

All 13 automated tests pass:

```bash
python -m unittest tests.test_inventory -v
```

Cases covered:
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
13. Best-seller tie rule (highest SKU alphabetically)

## Limitations

- CLI only (no graphical interface in the core submission; a separate web UI package was developed for demonstration).
- Transaction IDs are simple object IDs, not persistent UUIDs.
- No multi-user or concurrent access support.
- No authentication or role-based permissions.
- Best-seller tie rule is simple (highest SKU); more sophisticated rules could be added.
- Recursive helper is intentionally simple for educational demonstration.
- Synthetic data only — not intended for production use with real customer information.

## Final Feature Checklist

- [x] Unique SKU product management and partial name search  
- [x] Validated restocking and sales with no partial state changes  
- [x] Reports for inventory, low stock, sales history, revenue, units, category/product totals, and best seller  
- [x] Classes, modules, lists/dictionaries, specific exceptions, tests, JSON persistence, inheritance, and one recursive helper  
- [x] Public GitHub repository, complete README, final report, presentation  

## Contribution Summary

All work completed individually. Key design decisions documented above.

---

*Synthetic data only. No real customer information is present.*
