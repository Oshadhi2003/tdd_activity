# tests/test_logic.py
import pytest
from unittest.mock import Mock

# Notice this changed to "from src.logic"!
from src.logic import (
    Product, Catalog, Cart, DiscountEngine, 
    CheckoutService, OrderService
)

# --- Requirement A ---
def test_create_product_requires_sku_name_price():
    p = Product(sku="ITEM-1", name="Keyboard", price=50.0)
    assert p.sku == "ITEM-1"

def test_product_price_cannot_be_negative():
    with pytest.raises(ValueError, match="Price cannot be negative"):
        Product(sku="BAD-1", name="Broken", price=-10.0)

def test_catalog_adds_and_searches_product():
    catalog = Catalog()
    p = Product(sku="ITEM-1", name="Keyboard", price=50.0)
    catalog.add(p)
    assert catalog.get_by_sku("ITEM-1") == p

def test_search_missing_sku_returns_none():
    catalog = Catalog()
    assert catalog.get_by_sku("MISSING") is None

# --- Requirement B & C ---
def test_cart_add_item_and_calculate_total():
    mock_catalog = Mock()
    mock_catalog.get_by_sku.return_value = Mock(price=10.0)
    cart = Cart(mock_catalog)
    cart.add_item("ITEM-1", 2)
    assert cart.total() == 20.0

def test_cart_remove_item():
    mock_catalog = Mock()
    mock_catalog.get_by_sku.return_value = Mock(price=10.0)
    cart = Cart(mock_catalog)
    cart.add_item("ITEM-1", 2)
    cart.remove_item("ITEM-1")
    assert "ITEM-1" not in cart.items

def test_cart_add_invalid_product_raises_error():
    mock_catalog = Mock()
    mock_catalog.get_by_sku.return_value = None
    cart = Cart(mock_catalog)
    with pytest.raises(ValueError, match="Product not in catalog"):
        cart.add_item("MISSING", 1)

def test_cart_quantity_must_be_positive():
    cart = Cart(Mock())
    with pytest.raises(ValueError, match="Quantity must be > 0"):
        cart.add_item("ITEM-1", 0)

def test_add_item_fails_when_inventory_insufficient():
    mock_catalog = Mock()
    mock_catalog.get_by_sku.return_value = Mock(price=10.0)
    mock_inventory = Mock()
    mock_inventory.getAvailable.return_value = 5
    
    cart = Cart(catalog=mock_catalog, inventory=mock_inventory)
    with pytest.raises(ValueError, match="Insufficient inventory"):
        cart.add_item("ITEM-1", 10)

# --- Requirement D ---
def test_bulk_discount_applies_10_percent_off_line_item():
    mock_catalog = Mock()
    mock_catalog.get_by_sku.return_value = Mock(price=10.0)
    mock_inventory = Mock()
    mock_inventory.getAvailable.return_value = 50
    
    cart = Cart(mock_catalog, mock_inventory)
    cart.add_item("ITEM-1", 10)
    
    engine = DiscountEngine()
    assert engine.calculate_total(cart) == 90.0

def test_order_discount_applies_5_percent_off_total():
    mock_catalog = Mock()
    mock_catalog.get_by_sku.return_value = Mock(price=500.0)
    mock_inventory = Mock()
    mock_inventory.getAvailable.return_value = 50
    
    cart = Cart(mock_catalog, mock_inventory)
    cart.add_item("ITEM-2", 2)
    
    engine = DiscountEngine()
    assert engine.calculate_total(cart) == 950.0

# --- Requirement E ---
def test_checkout_returns_true_on_successful_payment():
    mock_gateway = Mock()
    mock_gateway.charge.return_value = True
    checkout = CheckoutService(payment_gateway=mock_gateway)
    is_success = checkout.process_payment(total_amount=950.0)
    assert is_success is True

def test_checkout_returns_false_on_failed_payment():
    mock_gateway = Mock()
    mock_gateway.charge.return_value = False
    checkout = CheckoutService(payment_gateway=mock_gateway)
    is_success = checkout.process_payment(total_amount=950.0)
    assert is_success is False

# --- Requirement F ---
def test_successful_order_is_saved_to_repository():
    mock_repository = Mock()
    mock_cart = Mock()
    order_service = OrderService(repository=mock_repository)
    
    saved_order = order_service.place_order(cart=mock_cart, total_amount=950.0)
    
    mock_repository.save.assert_called_once_with(saved_order)
    assert saved_order.total == 950.0