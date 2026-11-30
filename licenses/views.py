from django.conf import settings
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from accounts.mixins import RoleRequiredMixin
from licenses.forms import LicenseForm
from licenses.models import License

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


class LicenseUpdateView(RoleRequiredMixin, UpdateView):
    model = License
    form_class = LicenseForm
    success_url = reverse_lazy("license-list")
    roles = ("manager", "staff")


class LicenseDeleteView(RoleRequiredMixin, DeleteView):
    model = License
    success_url = reverse_lazy("license-list")
    roles = ("manager", "staff")
