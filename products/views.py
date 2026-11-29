from django.urls import reverse_lazy
from django.views.generic import DetailView, ListView
from django.views.generic.edit import UpdateView, CreateView, DeleteView

from accounts.mixins import RoleRequiredMixin
from products.forms import ProductForm
from products.models import Product

ALL_ROLES = ("manager", "staff", "distributor")
MANAGER_ONLY = ("manager",)


class ProductsListView(RoleRequiredMixin, ListView):
    model = Product
    roles = ALL_ROLES


class ProductDetailView(RoleRequiredMixin, DetailView):
    model = Product
    roles = ALL_ROLES


class ProductUpdateView(RoleRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    success_url = reverse_lazy("product-list")
    roles = MANAGER_ONLY


class ProductCreateView(RoleRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    success_url = reverse_lazy("product-list")
    roles = MANAGER_ONLY


class ProductDeleteView(RoleRequiredMixin, DeleteView):
    model = Product
    success_url = reverse_lazy("product-list")
    roles = MANAGER_ONLY
