from django.db.models.query_utils import Q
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

    def get_queryset(self):
        app_name = self.request.GET.get("app_name", "")
        app = self.request.GET.get("app_code", "")
        queryset = Product.objects.prefetch_related("bundled_products").all()
        try:
            app_pk=int(app)
            queryset = queryset.filter(
                Q(pk=app_pk) | Q(bundled_products__pk=app_pk)
            ).distinct()
        except ValueError:
            pass
        return queryset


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
