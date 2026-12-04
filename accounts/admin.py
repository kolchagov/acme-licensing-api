from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

from accounts.forms import RegisterForm, UserDetailForm
from accounts.signals import account_updated

UserModel = get_user_model()

@admin.register(UserModel)
class UserDetailAdmin(UserAdmin):
    add_form = RegisterForm
    form = UserDetailForm
    # I don't know what kind of black magic is this, but without it admin cannot add new user...
    # some non-existent fields raise errors, fu**** !@E*(*&$#@%#@!$%#^&$***
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("username", "password1", "password2")}),
    )

    list_display = ["username", "get_full_name", "is_company", "company_name", "iban", "date_joined"]
    list_filter = ["is_company", "is_staff", "is_active", "groups"]
    search_fields = ["username", "email", "company_name"]

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # admin edits bypass the custom views, so notify here too
        if change:
            account_updated.send(sender=UserModel, user=obj, reason="admin")



