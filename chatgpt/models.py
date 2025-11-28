from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse

# Create your models here.

class UploadedImage(models.Model):
    image = models.ImageField(upload_to='uploads/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

class Product(models.Model):
    name = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to="products/", blank=True, null=True)

    def get_absolute_url(self):
        return reverse("product_detail", args=[self.slug])

    def __str__(self):
        return f'Name: {self.name}, slug: {self.slug}'


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=255,default="N/A")
    email = models.EmailField()
    address = models.TextField(default="N/A")
    city = models.CharField(max_length=100, default="Unknown")
    zip = models.CharField(max_length=20, default="00000")
    country = models.CharField(max_length=100, default="Unknown")
    created = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    paid = models.BooleanField(default=False)

    @property
    def total_price(self):
        return sum(item.line_total for item in self.items.all())

    def __str__(self):
	    return f"Order {self.id} by {self.name}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    item_price = models.DecimalField(max_digits=8, decimal_places=2)

    @property
    def line_total(self):
        return self.quantity * self.item_price