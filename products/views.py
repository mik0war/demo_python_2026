from django.contrib.auth import logout
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, redirect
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

def log_as_guest(request):
    logout(request)
    return redirect(reverse_lazy('list'))


# Create your views here.
from django.views.generic import ListView

from django.db.models import Q
class ListView(ListView):
    model = Product
    template_name = 'products_list.html'
    context_object_name = 'products'

    def get_queryset(self):
        queryset = super().get_queryset()

        # 1. Поиск (параметр 'q')
        q = self.request.GET.get('q', '')
        if q:
            queryset = queryset.filter(
                Q(name__icontains=q) |
                Q(articul__icontains=q) |
                Q(category__icontains=q) |
                Q(producer__icontains=q) |
                Q(supplier__icontains=q) |
                Q(description__icontains=q)
            )

        # 2. Фильтр по поставщику (параметр 'supplier')
        supplier = self.request.GET.get('supplier', '')
        if supplier and supplier != 'all':
            queryset = queryset.filter(supplier=supplier)

        # 3. Сортировка (параметр 'sort')
        sort = self.request.GET.get('sort', 'name')
        if sort == 'price_asc':
            queryset = queryset.order_by('price')
        elif sort == 'price_desc':
            queryset = queryset.order_by('-price')
        elif sort == 'quantity_asc':
            queryset = queryset.order_by('quantity')
        elif sort == 'quantity_desc':
            queryset = queryset.order_by('-quantity')
        elif sort == 'discount_asc':
            queryset = queryset.order_by('discount')
        elif sort == 'discount_desc':
            queryset = queryset.order_by('-discount')
        else:
            # по умолчанию сортировка по имени
            queryset = queryset.order_by('name')

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Передаём текущие параметры, чтобы подставить в форму
        context['current_q'] = self.request.GET.get('q', '')
        context['current_supplier'] = self.request.GET.get('supplier', '')
        context['current_sort'] = self.request.GET.get('sort', 'name')
        # Список уникальных поставщиков для выпадающего списка
        context['suppliers'] = Product.objects.values_list('supplier', flat=True).distinct().order_by('supplier')
        return context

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
