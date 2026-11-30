from typing import Any

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView, DeleteView

from accounts.forms import RegisterForm, UserDetailForm, ProfileEditForm, PasswordChangeForm, AdminProfileEditForm

UserModel = get_user_model()


class RegisterView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    form_class = RegisterForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('account-list')

    def test_func(self):
        return self.request.user.is_staff

class AccountEditView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = UserModel
    form_class = ProfileEditForm
    template_name = "accounts/profile.html"
    success_url = reverse_lazy('customers-list')

    def test_func(self):
        # allow only own account
        return self.request.user.is_staff or self.request.user.pk == self.kwargs['pk']

class AdminAccountEditView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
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

def password_change_view(request, pk):
    if request.method == 'POST':
        pass_form = PasswordChangeForm(user=request.user, data=request.POST)
        if pass_form.is_valid():
            pass_form.save()
    else:
        pass_form = PasswordChangeForm(user=request.user)
    context ={'password_form': pass_form}
    return render(request, 'accounts/password_change.html', context)