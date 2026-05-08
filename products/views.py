from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from products.forms import ProductForm
from products.models import Product, User

def hash_pass(request):
    users = User.objects.all()
    for user in users:
        if not user.password.startswith('pbkdf2'):
            user.set_password(user.password)
            user.save()

    return HttpResponse('ok')


# Create your views here.
from django.views.generic import ListView

class ListView(ListView):
    model = Product
    template_name = 'products_list.html'
    context_object_name = 'products'

class ProductCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'product_form.html'
    success_url = reverse_lazy('list')

    def test_func(self):
        return self.request.user.role == 'admin'


class ProductUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'product_form.html'
    success_url = reverse_lazy('list')

    def test_func(self):
        return self.request.user.role == 'admin'

class ProductDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Product
    success_url = reverse_lazy('list')

    def test_func(self):
        return self.request.user.role == 'admin'

    def delete(self, request, *args, **kwargs):
        if request.user.role != 'admin':
            return HttpResponseRedirect(self.success_url)
        return super().delete(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        if request.user.role != 'admin':
            return HttpResponseRedirect(self.success_url)
        return self.delete(request, *args, **kwargs)
