from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserChangeForm, UserCreationForm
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


class RegisterForm(BootstrapForm, UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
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
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit)
        # user have to be saved first
        if commit and user.is_company:
            # Must match the group created in accounts/apps.py.
            group = Group.objects.get(name=settings.DISTRIBUTOR_GROUP)
            user.groups.add(group)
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

