
from django.db import models

# Create your models here.

class PickupPoint(models.Model):
    address = models.TextField()

class Product(models.Model):
    articul = models.TextField()
    name = models.TextField()
    measures = models.TextField()
    price = models.FloatField()
    supplier = models.TextField()
    producer = models.TextField()
    category = models.TextField()
    discount = models.IntegerField()
    quantity = models.IntegerField()
    description = models.TextField()
    photo = models.ImageField(upload_to='media/', blank=True, null=True)

    orders = models.ManyToManyField('products.Order', through='OrderProduct')

    @property
    def final_price(self):
        return round(self.price * (100 - self.discount) / 100, 2)

from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    choices = (
        ('admin', 'Администратор'),
        ('manager', 'Менеджер'),
        ('client', 'Авторизованный клиент')
    )

    role = models.CharField('user_role', choices=choices,
                            max_length=20, default='client')

    def __str__(self):
        return self.get_full_name()


class Order(models.Model):
    date_order = models.DateField()
    date_completed = models.DateField()
    pickup_point = models.ForeignKey(PickupPoint, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    code = models.IntegerField()
    status = models.TextField()

    products = models.ManyToManyField(Product, through='OrderProduct')

class OrderProduct(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()

