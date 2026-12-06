from django.conf import settings
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from accounts.mixins import RoleRequiredMixin
from customers.models import Customer
from licenses.forms import LicenseForm
from licenses.models import License
from products.models import Product

ALL_ROLES = ("manager", "staff", "distributor")


class DistributorOwnLicensesMixin:
    """Distributors only see licenses of customers they own."""

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.role == "distributor":
            return queryset.filter(customer__owner=self.request.user)
        return queryset


class LicenseListView(DistributorOwnLicensesMixin, RoleRequiredMixin, ListView):
    model = License
    roles = ALL_ROLES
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
        if self.request.user.role == "distributor":
            customers = customers.filter(owner=self.request.user)
        context["customers"] = customers
        context["apps"] = Product.objects.order_by("name", "code")
        return context


class LicenseDetailView(DistributorOwnLicensesMixin, RoleRequiredMixin, DetailView):
    model = License
    roles = ALL_ROLES


class LicenseCreateView(RoleRequiredMixin, CreateView):
    model = License
    form_class = LicenseForm
    success_url = reverse_lazy("license-list")
    roles = ALL_ROLES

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

class LicenseUpdateView(RoleRequiredMixin, UpdateView):
    model = License
    form_class = LicenseForm
    success_url = reverse_lazy("license-list")
    roles = ("manager", "staff")


class LicenseDeleteView(RoleRequiredMixin, DeleteView):
    model = License
    success_url = reverse_lazy("license-list")
    roles = ("manager", "staff")
