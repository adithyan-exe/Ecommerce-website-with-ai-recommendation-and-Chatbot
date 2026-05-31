from django.shortcuts import render,redirect
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import *
from django.contrib.auth import authenticate, login as auth_login
from storeadmin.forms import *
import razorpay
from django.conf import settings

def index(request):
    return render(request, 'index.html')  





from django.contrib.auth.models import User
from .models import Customer


def register(request):

    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():

            email = form.cleaned_data['email']

            user = User.objects.create_user(
                username=email,  # email becomes username
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                email=email,
                password=form.cleaned_data['password']
            )

            Customer.objects.create(user=user)

            return redirect('login')

    else:
        form = RegisterForm()

    return render(request,'registration.html',{'form':form})



def login(request):

    if request.method == "POST":

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:

            auth_login(request, user)

            # If admin
            if user.is_staff or user.is_superuser:
                return redirect('dashboard')

            # Normal customer
            else:
                return redirect('allproducts')

        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')

def allproducts(request):

    products = Product.objects.all()
    categories = Category.objects.all()

    search = request.GET.get("search")
    category = request.GET.get("category")
    price_from = request.GET.get("price_from")
    price_to = request.GET.get("price_to")

    if search:
        products = products.filter(name__icontains=search)

    if category:
        products = products.filter(category_id=category)

    if price_from:
        products = products.filter(price__gte=price_from)

    if price_to:
        products = products.filter(price__lte=price_to)

    return render(request, 'allproducts.html', {
        'products': products,
        'categories': categories
    })




def add_to_cart(request, product_id):

    if not request.user.is_authenticated:
        return JsonResponse({"status": "login_required"})

    product = get_object_or_404(Product, id=product_id)

    cart, created = Cart.objects.get_or_create(user=request.user)

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return JsonResponse({
        "status": "success",
        "message": "Product added to cart"
    })



def cart(request):

    cart_items = []
    subtotal = 0

    if request.user.is_authenticated:

        cart = Cart.objects.filter(user=request.user).first()

        if cart:
            cart_items = CartItem.objects.filter(cart=cart)

            for item in cart_items:
                subtotal += item.product.price * item.quantity

    context = {
        "cart_items": cart_items,
        "subtotal": subtotal,
        "total": subtotal
    }

    return render(request, "cart.html", context)

from django.shortcuts import get_object_or_404, redirect

def increase_quantity(request, item_id):

    cart_item = get_object_or_404(CartItem, id=item_id)
    cart_item.quantity += 1
    cart_item.save()

    return redirect("cart")


def decrease_quantity(request, item_id):

    cart_item = get_object_or_404(CartItem, id=item_id)

    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
    else:
        cart_item.delete()

    return redirect("cart")

def remove_cart_item(request, item_id):

    cart_item = get_object_or_404(CartItem, id=item_id)
    cart_item.delete()

    return redirect("cart")

def product_single(request, id):
    product_info = Product.objects.get(id=id)

    product_name = product_info.name.lower()

    # get consequent names from rule table
    consequents = (
        rule.objects
        .filter(antecedent__iexact=product_name)
        .order_by('-lift', '-confidence')
        .values_list('consequent', flat=True)
        .distinct()[:5]
    )

    # fetch product details from Product table
    recommendations = Product.objects.filter(name__in=consequents)
    print("Product:", product_name)
    print("Rules:", list(consequents))

    return render(request, 'product-single.html', {
        'product': product_info,
        'recommendations': recommendations
    })



from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from .models import Product, Cart, CartItem, Order, OrderItem
import razorpay


# -----------------------------
# CHECKOUT
# -----------------------------

def checkout(request):

    product_id = request.GET.get("product_id") or request.POST.get("product_id")

    if product_id:

        # BUY NOW MODE
        product = get_object_or_404(Product, id=product_id)

        cart_items = [{
            "product": product,
            "quantity": 1
        }]

        subtotal = product.price

        request.session["buy_now_product"] = product.id

    else:

        # CART MODE
        cart = Cart.objects.filter(user=request.user).first()
        cart_items = CartItem.objects.filter(cart=cart)

        subtotal = sum(item.product.price * item.quantity for item in cart_items)

        request.session["buy_now_product"] = None

    form = ShippingAddressForm()

    if request.method == "POST":

        form = ShippingAddressForm(request.POST)

        if form.is_valid():

            address = form.save(commit=False)
            address.user = request.user
            address.save()

            return redirect("payment")

    context = {
        "cart_items": cart_items,
        "subtotal": subtotal,
        "total": subtotal,
        "form": form
    }

    return render(request, "checkout.html", context)


# -----------------------------
# PAYMENT
# -----------------------------

def payment(request):

    buy_now_product = request.session.get("buy_now_product")

    # -------------------------
    # DETERMINE ITEMS
    # -------------------------

    if buy_now_product:

        product = get_object_or_404(Product, id=buy_now_product)

        cart_items = [{
            "product": product,
            "quantity": 1
        }]

        subtotal = product.price

    else:

        cart = Cart.objects.filter(user=request.user).first()

        if not cart:
            return redirect("cart")

        cart_items = CartItem.objects.filter(cart=cart)

        if not cart_items.exists():
            return redirect("cart")

        subtotal = sum(item.product.price * item.quantity for item in cart_items)

    # -------------------------
    # CREATE ORDER ONLY ONCE
    # -------------------------

    order_id = request.session.get("current_order")

    if order_id:

        order = Order.objects.get(id=order_id)

    else:

        order = Order.objects.create(
            user=request.user,
            total_price=subtotal,
            status="Pending"
        )

        request.session["current_order"] = order.id

    # -------------------------
    # CREATE RAZORPAY ORDER
    # -------------------------

    client = razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )

    razorpay_order = client.order.create({
        "amount": int(subtotal * 100),
        "currency": "INR",
        "payment_capture": "1"
    })

    order.razorpay_order_id = razorpay_order["id"]
    order.save()

    context = {
        "cart_items": cart_items,
        "subtotal": subtotal,
        "total": subtotal,
        "amount": int(subtotal * 100),
        "razorpay_order_id": razorpay_order["id"],
        "razorpay_key": settings.RAZORPAY_KEY_ID,
        "order": order
    }

    return render(request, "payment.html", context)


# -----------------------------
# PAYMENT SUCCESS
# -----------------------------

def payment_success(request):

    payment_id = request.GET.get("payment_id")
    razorpay_order_id = request.GET.get("order_id")

    order = Order.objects.get(razorpay_order_id=razorpay_order_id)

    order.payment_id = payment_id
    order.status = "Paid"
    order.save()

    buy_now_product = request.session.get("buy_now_product")

    # -------------------------
    # BUY NOW ORDER ITEM
    # -------------------------

    if buy_now_product:

        product = Product.objects.get(id=buy_now_product)

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=1,
            price=product.price
        )

        # 🔻 Deduct stock
        product.stock -= 1
        product.save()

        request.session["buy_now_product"] = None

    else:

        # -------------------------
        # CART ORDER ITEMS
        # -------------------------

        cart = Cart.objects.filter(user=request.user).first()
        cart_items = CartItem.objects.filter(cart=cart)

        for item in cart_items:

            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

            # 🔻 Deduct stock
            product = item.product
            product.stock -= item.quantity
            product.save()

        cart_items.delete()

    # clear session order
    request.session["current_order"] = None

    return redirect("orders")

def orders(request):

    orders = Order.objects.filter(user=request.user).order_by("-created_at")

    order_items = OrderItem.objects.filter(order__in=orders).select_related("product", "order")

    return render(request, "orders.html", {
        "orders": orders,
        "order_items": order_items
    })

def cancel_order(request, order_id):

    order = Order.objects.get(id=order_id, user=request.user)

    if order.status != "Cancelled":
        order.status = "Cancelled"
        order.save()

    return redirect("orders")


from django.http import JsonResponse
from .models import Product
from .ai_chat import ask_gemini


def ai_chat(request):

    message = request.GET.get("message")

    products = Product.objects.all()[:50]

    product_data = "\n".join([
        f"{p.name} - ₹{p.price} - {p.category.category_name}"
        for p in products
    ])

    prompt = f"""
You are an ecommerce assistant.

Available products:
{product_data}

User question:
{message}

Suggest products if relevant.
"""

    answer = ask_gemini(prompt)

    return JsonResponse({"reply": answer})