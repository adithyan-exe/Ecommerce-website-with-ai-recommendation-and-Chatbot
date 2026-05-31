from django.shortcuts import render, get_object_or_404, redirect
from store.models import Category, Product
from .forms import *
# Create your views here.


import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
import pandas as pd
from django.db.models import Count, Sum
from django.contrib.auth.models import User
from django.shortcuts import render


def get_chart(fig):
    buffer = io.BytesIO()
    fig.savefig(buffer, format='png', bbox_inches="tight")
    buffer.seek(0)
    image_png = buffer.getvalue()
    buffer.close()
    graph = base64.b64encode(image_png)
    graph = graph.decode('utf-8')
    return graph


def dashboard(request):

    product_count = Product.objects.count()
    category_count = Category.objects.count()
    user_count = User.objects.count()
    order_count = Order.objects.count()

    sns.set_style("whitegrid")

    # -----------------------
    # Orders by Status Chart
    # -----------------------

    status_data = Order.objects.values('status').annotate(count=Count('id'))
    df_status = pd.DataFrame(status_data)

    fig1, ax1 = plt.subplots()

    if not df_status.empty:
        sns.barplot(x='status', y='count', data=df_status, ax=ax1)
        ax1.set_title("Orders by Status")

    chart1 = get_chart(fig1)
    plt.close()

    # -----------------------
    # Products by Category
    # -----------------------

    cat_data = Product.objects.values(
        'category__category_name'
    ).annotate(count=Count('id'))

    df_cat = pd.DataFrame(cat_data)

    fig2, ax2 = plt.subplots()

    if not df_cat.empty:
        ax2.pie(
            df_cat['count'],
            labels=df_cat['category__category_name'],
            autopct='%1.0f%%'
        )
        ax2.set_title("Products by Category")

    chart2 = get_chart(fig2)
    plt.close()

    # -----------------------
    # Monthly Revenue
    # -----------------------

    revenue = Order.objects.filter(
        status="Delivered"
    ).extra(
        {'month': "DATE_FORMAT(created_at, '%%Y-%%m')"}
    ).values(
        'month'
    ).annotate(
        total=Sum('total_price')
    )

    df_rev = pd.DataFrame(revenue)

    fig3, ax3 = plt.subplots()

    if not df_rev.empty:
        sns.lineplot(x='month', y='total', data=df_rev, marker="o", ax=ax3)
        ax3.set_title("Monthly Revenue")

    chart3 = get_chart(fig3)
    plt.close()

    context = {
        "category_count": category_count,
        "product_count": product_count,
        "user_count": user_count,
        "order_count": order_count,
        "chart1": chart1,
        "chart2": chart2,
        "chart3": chart3,
    }

    return render(request, "dashboard.html", context)


def manage_categories(request):

    categories = Category.objects.all()
    form = CategoryForm()

    # ADD CATEGORY
    if request.method == "POST":
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('manage_categories')

    context = {
        "form": form,
        "categories": categories,
    }

    return render(request, "manage_categories.html", context)

def delete_category(request, id):
    category = get_object_or_404(Category, id=id)
    category.delete()
    return redirect('manage_categories')


def manage_products(request, id=None):

    product_instance = None

    # EDIT MODE
    if id:
        product_instance = get_object_or_404(Product, id=id)

    # CATEGORY FILTER
    category_id = request.GET.get("category")

    products = Product.objects.select_related('category').all()

    if category_id:
        products = products.filter(category_id=category_id)

    categories = Category.objects.all()

    form = ProductForm(instance=product_instance)

    # ADD OR UPDATE
    if request.method == "POST":
        form = ProductForm(
            request.POST,
            request.FILES,
            instance=product_instance
        )

        if form.is_valid():
            form.save()
            return redirect('manage_products')

    context = {
        "form": form,
        "products": products,
        "categories": categories,
        "editing": product_instance is not None,
    }

    return render(request, "manage_products.html", context)

def delete_product(request, id):
    product = get_object_or_404(Product, id=id)
    product.delete()
    return redirect('manage_products')


def manage_orders(request):
    orders = Order.objects.all()
    return render(request, "manage_orders.html", {"orders": orders})

def update_order_status(request, id):

    order = get_object_or_404(Order, id=id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        order.status = new_status
        order.save()

    return redirect("manage_orders")



from django.contrib.auth import logout
from django.shortcuts import redirect

def logout_view(request):
    logout(request)
    return redirect("login")