from django.urls import path

from . import views

urlpatterns = [
    path("", views.menu, name="menu"),
    path("cart", views.cart_view, name="cart"),
    path("cart/add/<int:item_id>", views.add_to_cart, name="add"),
    path("cart/update/<int:item_id>", views.update_cart, name="update"),
    path("cart/checkout", views.checkout, name="checkout"),
    path("orders/<int:order_id>", views.order_detail, name="order"),
    path("board", views.board, name="board"),
    path("board/<int:order_id>/advance", views.advance, name="advance"),
]