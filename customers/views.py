from django.conf import settings
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from accounts.mixins import OwnerPermissionMixin, PermissionRequiredMixin, has_perm
from customers.forms import CustomerForm
from customers.models import Customer


class DistributorOwnCustomersMixin:
    """Distributors only see own customers."""

    def get_queryset(self):
        queryset = super().get_queryset()
        if has_perm(self.request.user, "customers.change_customer"):
            return queryset
        return queryset.filter(owner=self.request.user)


class CustomerListView(DistributorOwnCustomersMixin, PermissionRequiredMixin, ListView):
    model = Customer
    permission_required = "customers.view_customer"
    paginate_by = settings.PAGE_SIZE

    def get_queryset(self):
        queryset = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if q:
            queryset = queryset.filter(
                Q(name__icontains=q)
                | Q(contact_person__icontains=q)
                | Q(phone__icontains=q)
                | Q(email__icontains=q)
            )
        return queryset


class CustomerDetailView(DistributorOwnCustomersMixin, PermissionRequiredMixin, DetailView):
    model = Customer
    permission_required = "customers.view_customer"

    def get_queryset(self):
        # the detail page renders the customer's licenses table
        return super().get_queryset().prefetch_related("licenses__trial__app")


class CustomerCreateView(PermissionRequiredMixin, CreateView):
    model = Customer
    form_class = CustomerForm
    success_url = reverse_lazy("customers-list")
    permission_required = "customers.add_customer"

    def form_valid(self, form):
        # a distributor's customer is owned by that distributor
        form.instance.owner = self.request.user
        return super().form_valid(form)


class CustomerUpdateView(OwnerPermissionMixin, UpdateView):
    model = Customer
    form_class = CustomerForm
    success_url = reverse_lazy("customers-list")
    permission_required = "customers.change_customer"
    owner_bypass_permission = "customers.add_customer"


class CustomerDeleteView(OwnerPermissionMixin, DeleteView):
    model = Customer
    success_url = reverse_lazy("customers-list")
    permission_required = "customers.delete_customer"
    owner_bypass_permission = "customers.add_customer"

    def form_valid(self, form):
        if self.object.licenses.exists():
            messages.error(self.request, "Customer has licenses and cannot be deleted.")
            return redirect("customer-detail", pk=self.object.pk)
        return super().form_valid(form)
