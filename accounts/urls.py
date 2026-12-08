from django.contrib.auth.views import LoginView, LogoutView, PasswordResetView, PasswordResetDoneView, \
    PasswordResetConfirmView, PasswordResetCompleteView
from django.urls import path, include

from accounts.forms import LoginForm, PasswordResetRequestForm, SetNewPasswordForm
from accounts.views import RegisterView, AccountListView, AccountEditView, password_change_view, AdminAccountEditView, \
    DeleteAccountView

urlpatterns = [
    path('', AccountListView.as_view(), name='account-list'),
    path('login/', LoginView.as_view(authentication_form=LoginForm), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('register/', RegisterView.as_view(), name='register'),
    path('password-reset/', PasswordResetView.as_view(template_name='accounts/password_reset.html',
                                                      form_class=PasswordResetRequestForm),
         name='password_reset'),
    path('password-reset/done/', PasswordResetDoneView.as_view(template_name='accounts/password_reset_done.html'),
         name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/',
         PasswordResetConfirmView.as_view(template_name='accounts/password_reset_confirm.html',
                                          form_class=SetNewPasswordForm),
         name='password_reset_confirm'),
    path('password-reset-complete/',
         PasswordResetCompleteView.as_view(template_name='accounts/password_reset_complete.html'),
         name='password_reset_complete'),

    path('<int:pk>/', include([
        path('password/', password_change_view, name='password-change'),
        path('account/', AccountEditView.as_view(), name='account-update'),
        path('account-admin-edit/', AdminAccountEditView.as_view(), name='admin-account-update'),
        path('delete/', DeleteAccountView.as_view(), name='account-delete'),
    ])),
]
