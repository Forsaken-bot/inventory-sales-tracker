"""
prototype.py
Week 2 calculation prototype.
Stores one product name, price, and quantity; calculates and displays a two-decimal subtotal.
"""

def main():
    product_name = "Sample Widget"
    unit_price = 9.99
    quantity = 3
    subtotal = round(unit_price * quantity, 2)
    print(f"Product: {product_name}")
    print(f"Unit Price: ${unit_price:.2f}")
    print(f"Quantity: {quantity}")
    print(f"Subtotal: ${subtotal:.2f}")

if __name__ == "__main__":
    main()
