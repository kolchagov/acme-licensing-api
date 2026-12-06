from datetime import date

from django.core.exceptions import ValidationError
from django.test import TestCase
from model_bakery import baker

from licenses.forms import LicenseForm
from licenses.models import License
from customers.models import Customer
from products.models import Product
from trials.models import Trial


class ExpiryDateTests(TestCase):
    def test_expiry_before_license_date_is_rejected(self):
        license = License(version="1.0.0")
        license.license_date = date(2026, 1, 2)
        license.expiry_date = date(2026, 1, 1)
        with self.assertRaises(ValidationError):
            license.clean()

    def test_expiry_after_license_date_is_valid(self):
        license = License(version="1.0.0")
        license.license_date = date(2026, 1, 2)
        license.expiry_date = date(2026, 1, 3)
        license.clean()


class LicenseModelDuplicateTests(TestCase):
    def test_duplicate_trial__is_rejected(self):
        product = baker.make(Product, code="A01", name="TestApp XXXXX")
        trial = baker.make(Trial, device_sn="SN-001", app=product)
        customer = baker.make(Customer)
        baker.make(License, trial=trial, customer=customer, version="1.0.0")

        duplicate = License(trial=trial, customer=customer, version="1.0.0")
        with self.assertRaises(ValidationError) as ctx:
            duplicate.clean()
        self.assertIn("trial", ctx.exception.message_dict)


class LicenseFormDuplicateTests(TestCase):
    def test_duplicate_trial_code_is_rejected(self):
        product = baker.make(Product, code="A01", name="TestApp XXXXX")
        trial = baker.make(Trial, device_sn="SN-001", app=product)
        customer = baker.make(Customer)
        baker.make(License, trial=trial, customer=customer, version="1.0.0")

        form = LicenseForm(
            data={
                "trial_code": trial.trial_code,
                "customer": customer.pk,
                "version": "1.0.0",
            },
            user=None,
        )
        self.assertFalse(form.is_valid())
        self.assertIn("already exists", str(form.errors["trial_code"]))

