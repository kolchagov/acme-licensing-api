from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.dateparse import parse_date
from django.views.generic import DetailView, ListView
from django.views.generic.edit import CreateView, UpdateView, DeleteView

from accounts.mixins import PermissionRequiredMixin
from products.models import Product
from trials.forms import TrialForm
from trials.models import Trial


class TrialListView(PermissionRequiredMixin, ListView):
    model = Trial
    permission_required = "trials.view_trial"
    paginate_by = settings.PAGE_SIZE
    ordering = ["-pk"]

    def get_queryset(self):
        queryset = super().get_queryset().select_related("app")
        sn = self.request.GET.get("device_sn", "")
        app = self.request.GET.get("app", "")
        installed = parse_date(self.request.GET.get("installed", ""))
        if sn:
            queryset = queryset.filter(device_sn__icontains=sn)
        if app.isdigit():
            queryset = queryset.filter(app_id=app)
        if installed:
            queryset = queryset.filter(date_installed=installed)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["apps"] = Product.objects.order_by("name", "code")
        return context


class TrialDetailView(PermissionRequiredMixin, DetailView):
    model = Trial
    permission_required = "trials.view_trial"


class TrialCreateView(PermissionRequiredMixin, CreateView):
    model = Trial
    form_class = TrialForm
    success_url = reverse_lazy("trial-list")
    permission_required = "trials.add_trial"


class TrialUpdateView(PermissionRequiredMixin, UpdateView):
    model = Trial
    form_class = TrialForm
    success_url = reverse_lazy("trial-list")
    permission_required = "trials.change_trial"


class TrialDeleteView(PermissionRequiredMixin, DeleteView):
    model = Trial
    success_url = reverse_lazy("trial-list")
    permission_required = "trials.delete_trial"

    def form_valid(self, form):
        if hasattr(self.object, "license"):
            messages.error(self.request, "Trial has a license and cannot be deleted.")
            return redirect("trial-detail", pk=self.object.pk)
        return super().form_valid(form)
