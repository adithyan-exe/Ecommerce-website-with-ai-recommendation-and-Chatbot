from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('login', views.login, name='login'),
    path('register/', views.register, name="register"),
   
    path('allproducts', views.allproducts, name='allproducts'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart', views.cart, name='cart'),
    path('increase/<int:item_id>/', views.increase_quantity, name='increase_quantity'),
    path('decrease/<int:item_id>/', views.decrease_quantity, name='decrease_quantity'),
    path('remove-cart-item/<int:item_id>/', views.remove_cart_item, name='remove_cart_item'),
    path('product-single/<int:id>', views.product_single, name='product-single'),
    path("payment/", views.payment, name="payment"),
    path("checkout/", views.checkout, name="checkout"),
    path("payment-success/", views.payment_success, name="payment_success"),
    path("orders/", views.orders, name="orders"),
    path("cancel-order/<int:order_id>/", views.cancel_order, name="cancel_order"),



    path("ai-chat/", views.ai_chat, name="ai_chat")

]