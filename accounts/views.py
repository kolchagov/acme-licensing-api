from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.http import Http404
from django.http.request import HttpRequest
from django.http.response import HttpResponse
from django.shortcuts import render, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView, ListView, UpdateView, DeleteView

from .forms import RegisterForm, ProfileEditForm, PasswordChangeForm
from .signals import account_updated

UserModel = get_user_model()


class NotifyAccountUpdatedMixin:
    def form_valid(self, form):
        response = super().form_valid(form)
        account_updated.send(sender=UserModel, user=self.object, reason="profile")
        return response


class RegisterView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    form_class = RegisterForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('account-list')

    def test_func(self):
        return self.request.user.is_staff


class AccountEditView(NotifyAccountUpdatedMixin, LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = UserModel
    form_class = ProfileEditForm
    template_name = "accounts/profile.html"
    success_url = reverse_lazy('customers-list')

    def test_func(self):
        # allow only own account
        return self.request.user.is_staff or self.request.user.pk == self.kwargs['pk']


class AdminAccountEditView(NotifyAccountUpdatedMixin, LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = UserModel
    form_class = RegisterForm
    template_name = "accounts/profile.html"
    success_url = reverse_lazy('account-list')

    def test_func(self):
        # allow only admin
        return self.request.user.is_staff


class DeleteAccountView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = UserModel
    template_name = "accounts/confirm_delete.html"
    success_url = reverse_lazy('account-list')

    def test_func(self):
        # allow only admin
        return self.request.user.is_staff


class AccountListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = UserModel
    template_name = 'accounts/account_list.html'
    paginate_by = settings.PAGE_SIZE
    ordering = ["username"]

    def test_func(self):
        # admin-only access
        return self.request.user.is_staff

    def get_queryset(self):
        queryset = super().get_queryset()
        query_param = self.request.GET.get("q", "").strip()
        if query_param:
            queryset = queryset.filter(
                Q(username__icontains=query_param)
                | Q(first_name__icontains=query_param)
                | Q(last_name__icontains=query_param)
                | Q(email__icontains=query_param)
                | Q(company_name__icontains=query_param)
            )
        return queryset


@login_required
def password_change_view(request: HttpRequest, pk: int) -> HttpResponse:
    # self-service only: the form checks the current user's old password
    if pk != request.user.pk:
        raise Http404
    if request.method == 'POST':
        pass_form = PasswordChangeForm(user=request.user, data=request.POST)
        if pass_form.is_valid():
            pass_form.save()
            messages.success(request, 'Your password was successfully updated!')
            account_updated.send(sender=UserModel, user=request.user, reason="profile")
            return redirect(reverse('login'))
    else:
        pass_form = PasswordChangeForm(user=request.user)
    return render(request, 'accounts/password_change.html', {'password_form': pass_form})
