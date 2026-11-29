from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path, include

from accounts.forms import LoginForm
from accounts.views import RegisterView, AccountListView, AccountEditView, password_change_view, AdminAccountEditView, \
    DeleteAccountView

urlpatterns = [
    path('', AccountListView.as_view(), name='account-list'),
    path('login/', LoginView.as_view(authentication_form=LoginForm), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('register/', RegisterView.as_view(), name='register'),
    path('<int:pk>/', include([
        path('password/', password_change_view, name='password-change'),
        path('account/', AccountEditView.as_view(), name='account-update'),
        path('account-admin-edit/', AdminAccountEditView.as_view(), name='admin-account-update'),
        path('delete/', DeleteAccountView.as_view(), name='account-delete'),
    ])),
]
