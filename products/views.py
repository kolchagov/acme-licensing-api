from django.db.models.query_utils import Q
from django.urls import reverse_lazy
from django.views.generic import DetailView, ListView
from django.views.generic.edit import UpdateView, CreateView, DeleteView

from accounts.mixins import PermissionRequiredMixin
from products.forms import ProductForm
from products.models import Product


class ProductsListView(PermissionRequiredMixin, ListView):
    model = Product
    permission_required = "products.view_product"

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


class ProductDetailView(PermissionRequiredMixin, DetailView):
    model = Product
    permission_required = "products.view_product"


class ProductUpdateView(PermissionRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    success_url = reverse_lazy("product-list")
    permission_required = "products.change_product"


class ProductCreateView(PermissionRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    success_url = reverse_lazy("product-list")
    permission_required = "products.add_product"


class ProductDeleteView(PermissionRequiredMixin, DeleteView):
    model = Product
    success_url = reverse_lazy("product-list")
    permission_required = "products.delete_product"
