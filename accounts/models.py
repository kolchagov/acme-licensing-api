from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator, MinLengthValidator
from django.db import models
from django.utils.functional import cached_property

class User(AbstractUser):
    email = models.EmailField(
        verbose_name="Email address",
        help_text="Email address of the user (required).",
    )

    is_company = models.BooleanField(
        default=False,
        verbose_name="Company account",
        help_text="Check if this account represents a distributor or our staff.",
    )

    company_name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        validators=[
            MinLengthValidator(5, message="Enter a valid Company Name."),
        ],
        help_text="Legal name of the company, required for distributors.",
    )
    logo = models.ImageField(
        upload_to="account_logos/",
        blank=True,
        null=True,
        help_text="Company logo.",
    )
    iban = models.CharField(
        max_length=34,
        blank=True,
        null=True,
        verbose_name="IBAN",
        validators=[
            RegexValidator(
                r'^[A-Z]{2}\d{2}[A-Z0-9]{11,30}$',
                message="Enter a valid Bank Account."
            )
        ],
        help_text="IBAN for invoicing, e.g. BG00ABCD1234567890.",
    )

    def __str__(self):
        return self.company_name or self.username

    @cached_property
    def role(self):
        """One of 'manager', 'distributor' or 'staff' - see accounts/mixins.py."""
        if self.is_staff or self.is_superuser:
            return "manager"
        if self.groups.filter(name=settings.MANAGER_GROUP).exists():
            return "manager"
        if self.groups.filter(name=settings.DISTRIBUTOR_GROUP).exists():
            return "distributor"
        return "staff"

    def _check_company_name(self):
        if self.is_company and not self.company_name:
            raise ValidationError({
                'company_name': 'Company name is required for distributors.',
            })

    def clean(self):
        super().clean()
        self._check_company_name()

    def save(self, *args, **kwargs):
        # clean() is skipped by create_user/createsuperuser/seed data
        self._check_company_name()
        super().save(*args, **kwargs)
