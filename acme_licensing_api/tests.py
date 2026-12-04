from datetime import timedelta

from django.core import mail
from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import timezone

from acme_licensing_api.tasks import global_expiration_check
from acme_licensing_api.utils import luhn_checksum, is_luhn_valid, parse_trial_code
from acme_licensing_api.validators import app_version_validator
from customers.models import Customer
from django.core.exceptions import ValidationError
from licenses.models import License
from products.models import Product
from trials.models import Trial


class LuhnTests(SimpleTestCase):
    def test_check_digit_validates(self):
        base = "11010001"
        self.assertEqual(luhn_checksum(base), 3)
        self.assertTrue(is_luhn_valid(base + str(luhn_checksum(base))))
        self.assertFalse(is_luhn_valid("110100015"))
        self.assertTrue(is_luhn_valid("110100013"))


class ParseTrialCodeTests(SimpleTestCase):
    def test_splits_into_app_code_and_trial_id(self):
        self.assertEqual(parse_trial_code("110100013"), ("A01", 1))
        # app code L22, trial 1234 -> prefix 22, base 22 + 22 + 1234 + check digit
        base = "22221234"
        self.assertEqual(
            parse_trial_code(base + str(luhn_checksum(base))), ("L22", 1234)
        )

    def test_rejects_bad_codes(self):
        for code in ("110100015", "11010001", "11O100013"):
            with self.assertRaises(ValueError):
                parse_trial_code(code)


class AppVersionValidatorTests(SimpleTestCase):
    def test_version_validator_accepts_and_rejects(self):
        validator = app_version_validator()
        for version in ("1.0.0", "2.0-beta1", "1.2.3-rc2"):
            validator(version)
        for version in ("abc", ""):
            with self.assertRaises(ValidationError):
                validator(version)


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class GlobalExpirationCheckTests(TestCase):
    def test_reports_only_licenses_expiring_within_two_weeks(self):
        today = timezone.localdate()
        product = Product.objects.create(code="T01", name="Test Product")
        customer = Customer.objects.create(
            name="Test Customer", contact_person="John Doe",
            uic="123456789", phone="123456789", email="customer@example.com",
        )
        in_window = License.objects.create(
            trial=Trial.objects.create(device_sn="SN-1", app=product),
            customer=customer, version="1.0.0",
            expiry_date=today + timedelta(days=3),
        )
        expired = License.objects.create(
            trial=Trial.objects.create(device_sn="SN-2", app=product),
            customer=customer, version="1.0.0",
            expiry_date=today - timedelta(days=1),
        )
        too_far = License.objects.create(
            trial=Trial.objects.create(device_sn="SN-3", app=product),
            customer=customer, version="1.0.0",
            expiry_date=today + timedelta(days=30),
        )

        global_expiration_check()

        self.assertEqual(len(mail.outbox), 1)
        body = mail.outbox[0].body
        self.assertIn(f"ID:{in_window.id} expires {in_window.expiry_date}", body)
        self.assertNotIn(f"ID:{expired.id}", body)
        self.assertNotIn(f"ID:{too_far.id}", body)
