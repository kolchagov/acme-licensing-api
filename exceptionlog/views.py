from django.conf import settings
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DetailView, DeleteView

from accounts.mixins import RoleRequiredMixin
from exceptionlog.forms import ExceptionLogForm
from exceptionlog.models import ExceptionLog


class ExceptionLogListView(RoleRequiredMixin, ListView):
    model = ExceptionLog
    ordering = ["-timestamp"]
    roles = ("manager", "staff")
    paginate_by = settings.PAGE_SIZE


class ExceptionLogCreateView(RoleRequiredMixin, CreateView):
    model = ExceptionLog
    form_class = ExceptionLogForm
    success_url = reverse_lazy("exceptionlog-list")
    roles = ("manager",)


class ExceptionLogDetailView(RoleRequiredMixin, DetailView):
    model = ExceptionLog
    roles = ("manager", "staff")


class ExceptionLogDeleteView(RoleRequiredMixin, DeleteView):
    model = ExceptionLog
    success_url = reverse_lazy("exceptionlog-list")
    roles = ("manager",)
