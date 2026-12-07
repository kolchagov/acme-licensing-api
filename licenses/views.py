from django.conf import settings
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from accounts.mixins import PermissionRequiredMixin, has_perm
from customers.models import Customer
from licenses.forms import LicenseForm
from licenses.models import License
from products.models import Product


class DistributorOwnLicensesMixin:
    """Distributors only see licenses of customers they own."""

    def get_queryset(self):
        queryset = super().get_queryset()
        if has_perm(self.request.user, "licenses.change_license"):
            return queryset
        return queryset.filter(customer__owner=self.request.user)


class LicenseListView(DistributorOwnLicensesMixin, PermissionRequiredMixin, ListView):
    model = License
    permission_required = "licenses.view_license"
    paginate_by = settings.PAGE_SIZE
    ordering = ["-license_date", "-id"]

    def get_queryset(self):
        queryset = super().get_queryset().select_related("customer", "trial__app")
        customer = self.request.GET.get("customer", "")
        app = self.request.GET.get("app", "")
        if customer.isdigit():
            queryset = queryset.filter(customer_id=customer)
        if app.isdigit():
            queryset = queryset.filter(trial__app_id=app)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        customers = Customer.objects.all()  # Meta.ordering is by name
        if not has_perm(self.request.user, "licenses.change_license"):
            customers = customers.filter(owner=self.request.user)
        context["customers"] = customers
        context["apps"] = Product.objects.order_by("name", "code")
        return context


class LicenseDetailView(DistributorOwnLicensesMixin, PermissionRequiredMixin, DetailView):
    model = License
    permission_required = "licenses.view_license"


class LicenseCreateView(PermissionRequiredMixin, CreateView):
    model = License
    form_class = LicenseForm
    success_url = reverse_lazy("license-list")
    permission_required = "licenses.add_license"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def get_initial(self):
        # shortcut for trial code, used by staff members
        initial = super().get_initial()
        trial_code = self.request.GET.get("trial_code", "").strip()
        if trial_code:
            initial["trial_code"] = trial_code
        return initial

class LicenseUpdateView(PermissionRequiredMixin, UpdateView):
    model = License
    form_class = LicenseForm
    success_url = reverse_lazy("license-list")
    permission_required = "licenses.change_license"


class LicenseDeleteView(PermissionRequiredMixin, DeleteView):
    model = License
    success_url = reverse_lazy("license-list")
    permission_required = "licenses.delete_license"
