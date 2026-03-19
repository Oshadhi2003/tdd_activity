# src/logic.py

class Product:
    def __init__(self, sku, name, price):
        if price < 0:
            raise ValueError("Price cannot be negative")
        self.sku = sku
        self.name = name
        self.price = price

class Catalog:
    def __init__(self):
        self.products = {}

    def add(self, product):
        self.products[product.sku] = product

    def get_by_sku(self, sku):
        return self.products.get(sku)

class Cart:
    def __init__(self, catalog, inventory=None):
        self.catalog = catalog
        self.inventory = inventory
        self.items = {}

    def add_item(self, sku, quantity):
        if quantity <= 0:
            raise ValueError("Quantity must be > 0")
        if not self.catalog.get_by_sku(sku):
            raise ValueError("Product not in catalog")
        
        # Inventory check
        if self.inventory and self.inventory.getAvailable(sku) < quantity:
            raise ValueError("Insufficient inventory")
            
        self.items[sku] = self.items.get(sku, 0) + quantity

    def remove_item(self, sku):
        if sku in self.items:
            del self.items[sku]

    def total(self):
        cart_total = 0.0
        for sku, qty in self.items.items():
            product = self.catalog.get_by_sku(sku)
            cart_total += product.price * qty
        return cart_total

class DiscountEngine:
    def calculate_total(self, cart):
        subtotal = 0.0
        for sku, qty in cart.items.items():
            product = cart.catalog.get_by_sku(sku)
            line_price = product.price * qty
            
            if qty >= 10:
                line_price *= 0.90  # 10% off bulk
                
            subtotal += line_price
            
        if subtotal >= 1000.0:
            subtotal *= 0.95  # 5% off order
            
        return subtotal

class CheckoutService:
    def __init__(self, payment_gateway):
        self.payment_gateway = payment_gateway

    def process_payment(self, total_amount):
        return self.payment_gateway.charge(total_amount)

class Order:
    def __init__(self, cart, total):
        self.cart = cart
        self.total = total
        self.id = None

class OrderService:
    def __init__(self, repository):
        self.repository = repository

    def place_order(self, cart, total_amount):
        new_order = Order(cart, total_amount)
        self.repository.save(new_order)
        return new_order