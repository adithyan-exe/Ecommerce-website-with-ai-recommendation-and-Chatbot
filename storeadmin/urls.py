from django.urls import path
from store.views import *
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('categories/', views.manage_categories, name='manage_categories'),
    path('category/delete/<int:id>/', views.delete_category, name='delete_category'),
    path('products/', views.manage_products, name='manage_products'),
    path('products/edit/<int:id>/', views.manage_products, name='edit_product'),
    path('product/delete/<int:id>/', views.delete_product, name='delete_product'),
    path('manage-orders/', views.manage_orders, name='manage_orders'),
    path("update-order-status/<int:id>/",views.update_order_status,name="update_order_status"),
    path("logout/", views.logout_view, name="logout")
]