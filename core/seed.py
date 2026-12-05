from decimal import Decimal

from .models import Category, MenuItem, Order, OrderItem

MENU = {
    "Starters": [("Garlic Bread", "Herb butter", "4.50"), ("Tomato Soup", "Basil oil", "5.50")],
    "Mains": [("Margherita Pizza", "Tomato, mozzarella, basil", "12.50"),
              ("Beef Burger", "Cheddar, pickles, fries", "14.00"),
              ("Mushroom Risotto", "Porcini, parmesan", "13.20")],
    "Desserts": [("Tiramisu", "Mascarpone, espresso", "6.50")],
}


def seed():
    """Create demo data once. Safe to call on every request."""
    if Category.objects.exists():
        return False
    for position, (name, items) in enumerate(MENU.items()):
        category = Category.objects.create(name=name, position=position)
        for item_name, description, price in items:
            MenuItem.objects.create(category=category, name=item_name,
                                    description=description, price=Decimal(price))
    pizza = MenuItem.objects.get(name="Margherita Pizza")
    soup = MenuItem.objects.get(name="Tomato Soup")
    order = Order.objects.create(customer="Table 6", table=6, status="preparing")
    OrderItem.objects.create(order=order, item=pizza, quantity=2, unit_price=pizza.price)
    OrderItem.objects.create(order=order, item=soup, quantity=1, unit_price=soup.price)
    return True