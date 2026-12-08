from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm as DjangoPasswordChangeForm, \
    PasswordResetForm as DjangoPasswordResetForm, SetPasswordForm as DjangoSetPasswordForm, \
    UserChangeForm, UserCreationForm
from django.contrib.auth.models import Group
from django.conf import settings

from acme_licensing_api.forms import BootstrapForm

UserModel = get_user_model()

# Shared between the registration and the admin form so labels/placeholders stay in one place.
PROFILE_WIDGETS = {
    "username": forms.TextInput(
        attrs={"placeholder": "topuser"}
    ),
    "email": forms.EmailInput(
        attrs={"placeholder": "j.doe@company.bg"}
    ),
    "first_name": forms.TextInput(
        attrs={"placeholder": "Ivan"}
    ),
    "last_name": forms.TextInput(
        attrs={"placeholder": "Petrov"}
    ),
    "company_name": forms.TextInput(
        attrs={"placeholder": "Acme Distributors Ltd."}
    ),
    "iban": forms.TextInput(
        attrs={"placeholder": "BG00ABCD1234567890"}
    ),
}

PROFILE_HELP_TEXTS = {
    "username": "Used to log in. Letters only.",
    "email": "Used for password restore and notifications.",
    "is_company": "Check if this account represents a distributor.",
    "company_name": "Legal name of the company, required for distributors.",
    "iban": "IBAN CODE (only for distributors)",
    "logo": "Optional company logo.",
}


class LoginForm(BootstrapForm, AuthenticationForm):
    pass


class PasswordResetRequestForm(BootstrapForm, DjangoPasswordResetForm):
    pass


class SetNewPasswordForm(BootstrapForm, DjangoSetPasswordForm):
    pass


class PasswordChangeForm(BootstrapForm, DjangoPasswordChangeForm):
    pass


class RegisterForm(BootstrapForm, UserCreationForm):
    def __init__(self, *args, **kwargs):
        self._username = None
        self._original_password = None
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            # Username can't change after registration.
            self.fields["username"].disabled = True
            self._username = self.instance.username
            self._original_password = self.instance.password
            # Blank passwords keep the current one.
            for name in ("password1", "password2"):
                self.fields[name].required = False
                self.fields[name].help_text = "Leave blank to keep the current password."
            self._errors = None # this prevents BootstrapForm mixin from setting errors in __init__

        self.fields["password1"].widget.attrs["placeholder"] = "At least 8 characters"
        self.fields["password2"].widget.attrs["placeholder"] = "Repeat the password"
        self.order_fields([
            "username",
            "password1",
            "password2",
            'email',
            "first_name",
            'last_name',
            'is_company',
            'company_name',
            "logo",
            'iban'
        ])

    def clean_username(self):
        return self.cleaned_data["username"].lower()

    def clean(self):
        cleaned_data = super().clean()
        is_company = cleaned_data.get("is_company")
        if is_company and not cleaned_data.get("company_name"):
            self.add_error("company_name", "Company name is required for distributors.")
        if self._username and cleaned_data.get("username") != self._username:
            self.add_error("username", "Username can't be changed. Delete user and create new.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        if self._original_password and not self.cleaned_data.get("password1"):
            # Blank password on edit: restore the stored hash.
            user.password = self._original_password
        if self._username:
            user.username = self._username
        if commit:
            user.save()
            # Must match the group created in accounts/apps.py.
            group = Group.objects.get(name=settings.DISTRIBUTOR_GROUP)
            if user.is_company:
                user.groups.add(group)
            else:
                user.groups.remove(group)  # staff
        return user

    class Meta(UserCreationForm.Meta):
        model = UserModel
        fields = ['username', 'email', 'first_name', 'last_name',
                  'is_company', 'company_name', "logo", 'iban']
        widgets = PROFILE_WIDGETS
        help_texts = PROFILE_HELP_TEXTS


# admin panel form
class UserDetailForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = UserModel
        fields = ["username", "email", "first_name", "last_name",
                  "is_company", "company_name", "logo", "iban"]
        widgets = PROFILE_WIDGETS
        help_texts = PROFILE_HELP_TEXTS

class AdminProfileEditForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = UserModel
        widgets = PROFILE_WIDGETS
        help_texts = PROFILE_HELP_TEXTS

# Profile form
class ProfileEditForm(BootstrapForm, UserChangeForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields.pop("password", None)  # remove password field

        # disable all company-related fields for staff
        if not self.instance.is_company:
            for prop in ('company_name', 'logo', 'iban'):
                self.fields[prop].disabled = True

    class Meta(UserChangeForm.Meta):
        model = UserModel
        fields = ["email", "first_name", "last_name", "company_name", "logo", "iban"]

        widgets = PROFILE_WIDGETS
        help_texts = PROFILE_HELP_TEXTS
