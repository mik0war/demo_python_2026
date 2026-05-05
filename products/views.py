from django.shortcuts import render
from django.views.generic import ListView

from products.models import Product


# Create your views here.

class ListView(ListView):
    model = Product
    template_name = 'products_list.html'
    context_object_name = 'products'