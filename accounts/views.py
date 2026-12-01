from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http.request import HttpRequest
from django.http.response import HttpResponseNotFound, HttpResponse
from django.shortcuts import render, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView, ListView, UpdateView, DeleteView

from accounts.forms import RegisterForm, ProfileEditForm, PasswordChangeForm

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


@login_required
def password_change_view(request: HttpRequest, pk: int) -> HttpResponse:
    # check credentials, return not found if no match
    if pk != request.user.pk and not request.user.is_staff:
        raise HttpResponseNotFound
    if request.method == 'POST':
        pass_form = PasswordChangeForm(user=request.user, data=request.POST)
        if pass_form.is_valid():
            pass_form.save()
            messages.success(request, 'Your password was successfully updated!')
            return redirect(reverse('login'))
    else:
        pass_form = PasswordChangeForm(user=request.user)
    return render(request, 'accounts/password_change.html', {'password_form': pass_form})
