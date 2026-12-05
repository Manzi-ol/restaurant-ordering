from decimal import Decimal

from django.test import TestCase

from .models import Category, MenuItem, Order, OrderItem
from .seed import seed


class OrderingTests(TestCase):
    def setUp(self):
        self.starters = Category.objects.create(name="Starters")
        self.mains = Category.objects.create(name="Mains", position=1)
        self.soup = MenuItem.objects.create(category=self.starters, name="Soup", price="5.00")
        self.pasta = MenuItem.objects.create(category=self.mains, name="Pasta", price="12.50")

    def add(self, item, qty=1):
        return self.client.post(f"/cart/add/{item.id}", {"qty": qty})

    def test_menu_and_cart_flow(self):
        self.assertIn("Pasta", self.client.get("/").content.decode())
        self.add(self.pasta, 2)
        self.assertIn("25.00", self.client.get("/cart").content.decode())
        self.client.post("/cart/checkout", {"customer": "Ada", "table": "4"})
        order = Order.objects.get()
        self.assertEqual(order.customer, "Ada")
        self.assertEqual(order.total(), Decimal("25.00"))
        self.assertNotIn("Pasta", self.client.get("/cart").content.decode())

    def test_quantity_and_sold_out_rules(self):
        for bad in (0, 21):
            self.add(self.pasta, bad)
            self.assertNotIn("Pasta", self.client.get("/cart").content.decode())
        self.add(self.pasta, 20)
        self.assertIn("Pasta", self.client.get("/cart").content.decode())
        self.pasta.available = False
        self.pasta.save()
        self.add(self.pasta)
        self.assertEqual(self.client.get("/cart").content.decode().count("Remove"), 1)

    def test_checkout_validation(self):
        self.add(self.soup)
        self.client.post("/cart/checkout", {"customer": "", "table": "3"})
        self.client.post("/cart/checkout", {"customer": "Ada", "table": "99"})
        self.assertEqual(Order.objects.count(), 0)
        self.client.post("/cart/checkout", {"customer": "Ada", "table": "3"})
        self.assertEqual(Order.objects.get().total(), Decimal("5.00"))

    def test_order_detail_shows_lines(self):
        order = Order.objects.create(customer="Ada", table=2)
        OrderItem.objects.create(order=order, item=self.soup, quantity=3, unit_price=self.soup.price)
        body = self.client.get(f"/orders/{order.id}").content.decode()
        self.assertIn("Soup", body)
        self.assertIn("15.00", body)

    def test_board_advances_order_to_served(self):
        order = Order.objects.create(customer="Ada", table=2)
        OrderItem.objects.create(order=order, item=self.pasta, quantity=1, unit_price=self.pasta.price)
        self.assertIn("Ada", self.client.get("/board").content.decode())
        for expected in ("preparing", "ready", "served"):
            self.client.post(f"/board/{order.id}/advance")
            order.refresh_from_db()
            self.assertEqual(order.status, expected)
        self.assertNotIn("Ada", self.client.get("/board").content.decode())

    def test_seed_is_idempotent(self):
        OrderItem.objects.all().delete()
        Order.objects.all().delete()
        MenuItem.objects.all().delete()
        Category.objects.all().delete()
        self.assertTrue(seed())
        count = MenuItem.objects.count()
        self.assertFalse(seed())
        self.assertEqual(MenuItem.objects.count(), count)
        self.assertEqual(Order.objects.count(), 1)