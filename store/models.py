from django.db import models
from django.contrib.auth.models import User
from django.utils.timezone import now




# Create your models here.


class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username
    
class Category(models.Model):
    category_name = models.CharField(max_length=100)
    category_image = models.ImageField(upload_to='uploads/categories/')
    def __str__(self):
        return self.category_name

class Product(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    image = models.ImageField(upload_to='uploads/Products/')
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    stock = models.IntegerField()

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
 

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)


from django.utils.timezone import now

from django.utils.timezone import now
from django.db import models
from django.contrib.auth.models import User


class Order(models.Model):

    STATUS_CHOICES = (
        ("Pending", "Pending"),
        ("Processing", "Processing"),
        ("Shipped", "Shipped"),
        ("Delivered", "Delivered"),
        ("Cancelled", "Cancelled"),
    )

    order_number = models.CharField(max_length=20, unique=True, blank=True)

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    razorpay_order_id = models.CharField(max_length=200, blank=True, null=True)
    payment_id = models.CharField(max_length=200, blank=True, null=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):

        if not self.order_number:

            year = now().year

            last_order = Order.objects.filter(
                order_number__startswith=f"ORD-{year}"
            ).order_by("-id").first()

            if last_order:
                last_number = int(last_order.order_number.split("-")[-1])
                new_number = last_number + 1
            else:
                new_number = 1

            self.order_number = f"ORD-{year}-{str(new_number).zfill(3)}"

        super().save(*args, **kwargs)

    def get_total(self):
        return sum(item.price * item.quantity for item in self.orderitem_set.all())

class OrderItem(models.Model):

    order = models.ForeignKey(Order, on_delete=models.CASCADE)

    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    quantity = models.IntegerField()

    price = models.DecimalField(max_digits=10, decimal_places=2)
    


class rule(models.Model):
    antecedent = models.CharField(max_length=200)
    consequent = models.CharField(max_length=200)
    confidence = models.FloatField()
    lift = models.FloatField()

    class Meta:
        db_table = 'rule'   # your MySQL table name
        managed = False     # because table already exists

class ShippingAddress(models.Model):

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)

    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True)

    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)

    created_at = models.DateTimeField(auto_now_add=True)