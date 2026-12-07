from django.conf import settings
from django.urls import reverse_lazy
from django.utils.dateparse import parse_date
from django.views.generic import ListView, CreateView, DetailView, DeleteView

from accounts.mixins import PermissionRequiredMixin
from exceptionlog.forms import ExceptionLogForm
from exceptionlog.models import ExceptionLog
from products.models import Product


class ExceptionLogListView(PermissionRequiredMixin, ListView):
    model = ExceptionLog
    ordering = ["-timestamp"]
    permission_required = "exceptionlog.view_exceptionlog"
    paginate_by = settings.PAGE_SIZE

    def get_queryset(self):
        queryset = super().get_queryset().select_related("app")
        params = self.request.GET
        app = params.get("app", "")
        level = params.get("level", "")
        day = parse_date(params.get("timestamp", ""))
        if day:
            queryset = queryset.filter(timestamp__date=day)
        if app.isdigit():
            queryset = queryset.filter(app_id=app)
        if level in ExceptionLog.Level.values:
            queryset = queryset.filter(level=level)
        for field in ("version", "message", "ip"):
            value = params.get(field, "").strip()
            if value:
                queryset = queryset.filter(**{f"{field}__icontains": value})
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["apps"] = Product.objects.order_by("name", "code")
        context["levels"] = ExceptionLog.Level.choices
        return context


class ExceptionLogCreateView(PermissionRequiredMixin, CreateView):
    model = ExceptionLog
    form_class = ExceptionLogForm
    success_url = reverse_lazy("exceptionlog-list")
    permission_required = "exceptionlog.add_exceptionlog"


class ExceptionLogDetailView(PermissionRequiredMixin, DetailView):
    model = ExceptionLog
    permission_required = "exceptionlog.view_exceptionlog"


class ExceptionLogDeleteView(PermissionRequiredMixin, DeleteView):
    model = ExceptionLog
    success_url = reverse_lazy("exceptionlog-list")
    permission_required = "exceptionlog.delete_exceptionlog"
