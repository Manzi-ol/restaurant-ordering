from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from .models import Category, MenuItem, Order, OrderItem
from .seed import seed


def menu(request):
    seed()
    categories = Category.objects.prefetch_related("items")
    count = sum(request.session.get("cart", {}).values())
    return render(request, "menu.html", {"categories": categories, "count": count,
                                         "error": request.GET.get("error", "")})


def add_to_cart(request, item_id):
    item = get_object_or_404(MenuItem, pk=item_id)
    try:
        qty = int(request.POST.get("qty", "1"))
    except (TypeError, ValueError):
        qty = 0
    if not item.available:
        return redirect("/?error=That+item+is+sold+out")
    if not 1 <= qty <= 20:
        return redirect("/?error=Quantity+must+be+between+1+and+20")
    cart = request.session.get("cart", {})
    cart[str(item.id)] = min(20, cart.get(str(item.id), 0) + qty)
    request.session["cart"] = cart
    return redirect("/cart")


def cart_view(request):
    cart = request.session.get("cart", {})
    lines, total = [], Decimal("0.00")
    for key, qty in cart.items():
        item = MenuItem.objects.filter(pk=key).first()
        if item:
            lines.append({"item": item, "qty": qty, "line": item.price * qty})
            total += item.price * qty
    return render(request, "cart.html", {"lines": lines, "total": total,
                                         "error": request.GET.get("error", "")})


def update_cart(request, item_id):
    cart = request.session.get("cart", {})
    key = str(item_id)
    action = request.POST.get("action")
    if key in cart:
        if action == "remove":
            cart.pop(key)
        elif action == "inc":
            cart[key] = min(20, cart[key] + 1)
        elif action == "dec":
            cart[key] -= 1
            if cart[key] <= 0:
                cart.pop(key)
        request.session["cart"] = cart
    return redirect("/cart")


@transaction.atomic
def checkout(request):
    cart = request.session.get("cart", {})
    customer = (request.POST.get("customer") or "").strip()
    try:
        table = int(request.POST.get("table") or 0)
    except ValueError:
        table = 0
    if not cart:
        return redirect("/?error=Your+cart+is+empty")
    if not customer:
        return redirect("/cart?error=Please+enter+a+name")
    if not 1 <= table <= 50:
        return redirect("/cart?error=Table+must+be+between+1+and+50")
    order = Order.objects.create(customer=customer, table=table)
    for key, qty in cart.items():
        item = MenuItem.objects.filter(pk=key, available=True).first()
        if item:
            OrderItem.objects.create(order=order, item=item, quantity=qty, unit_price=item.price)
    if not order.items.exists():
        order.delete()
        return redirect("/cart?error=No+available+items+matching+your+cart")
    request.session["cart"] = {}
    return redirect(f"/orders/{order.id}")


def order_detail(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related("items__item"), pk=order_id)
    return render(request, "order.html", {"order": order})


def board(request):
    active = Order.objects.prefetch_related("items__item").exclude(status="served")
    columns = [(label, code, [o for o in active if o.status == code])
               for code, label in Order.STATUS[:3]]
    return render(request, "board.html", {"columns": columns})


def advance(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    nxt = order.next_status()
    if nxt:
        order.status = nxt
        order.save(update_fields=["status"])
    return redirect("/board")