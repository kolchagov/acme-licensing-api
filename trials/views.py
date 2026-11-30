from django.conf import settings
from django.urls import reverse_lazy
from django.views.generic import DetailView, ListView
from django.views.generic.edit import CreateView, UpdateView, DeleteView

from accounts.mixins import RoleRequiredMixin
from trials.forms import TrialForm
from trials.models import Trial

ALL_ROLES = ("manager", "staff")


class TrialListView(RoleRequiredMixin, ListView):
    model = Trial
    roles = ALL_ROLES
    paginate_by = settings.PAGE_SIZE


class TrialDetailView(RoleRequiredMixin, DetailView):
    model = Trial
    roles = ALL_ROLES


class TrialCreateView(RoleRequiredMixin, CreateView):
    model = Trial
    form_class = TrialForm
    success_url = reverse_lazy("trial-list")
    roles = ("manager", "staff")


class TrialUpdateView(RoleRequiredMixin, UpdateView):
    model = Trial
    form_class = TrialForm
    success_url = reverse_lazy("trial-list")
    roles = ("manager", "staff")


class TrialDeleteView(RoleRequiredMixin, DeleteView):
    model = Trial
    success_url = reverse_lazy("trial-list")
    roles = ("manager", "staff")
