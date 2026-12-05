from decimal import Decimal

from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "name"]


class MenuItem(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="items")
    name = models.CharField(max_length=80)
    description = models.CharField(max_length=200, blank=True)
    price = models.DecimalField(max_digits=7, decimal_places=2)
    available = models.BooleanField(default=True)

    class Meta:
        ordering = ["category__position", "name"]

    def __str__(self):
        return self.name


class Order(models.Model):
    STATUS = [("new", "New"), ("preparing", "Preparing"), ("ready", "Ready"), ("served", "Served")]
    NEXT = {"new": "preparing", "preparing": "ready", "ready": "served"}
    customer = models.CharField(max_length=80)
    table = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=12, choices=STATUS, default="new")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def total(self):
        return sum((line.line_total() for line in self.items.all()), Decimal("0.00"))

    def next_status(self):
        return self.NEXT.get(self.status, "")


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    item = models.ForeignKey(MenuItem, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=7, decimal_places=2)

    def line_total(self):
        return self.unit_price * self.quantity