from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

from accounts.forms import RegisterForm, UserDetailForm

UserModel = get_user_model()

@admin.register(UserModel)
class UserDetailAdmin(UserAdmin):
    # Add view needs passwords -> RegisterForm; change view needs a read-only hash -> UserDetailForm.
    add_form = RegisterForm
    form = UserDetailForm

    list_display = ["username", "get_full_name", "is_company", "company_name", "iban", "date_joined"]
    list_filter = ["is_company", "is_staff", "is_active", "groups"]
    search_fields = ["username", "email", "company_name"]



