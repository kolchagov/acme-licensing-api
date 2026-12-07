from datetime import timedelta
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core import mail
from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import timezone

from acme_licensing_api.tasks import global_expiration_check, send_account_email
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
class AccountEmailTests(TestCase):
    def prepare_test_user(self, username, groups=(), **fields):
        user = get_user_model().objects.create_user(
            username=username, email=f"{username}@example.com", password="x", **fields
        )
        for name in groups:
            user.groups.add(Group.objects.get(name=name))
        mail.outbox.clear()
        with patch("acme_licensing_api.tasks.company_domain_ip", return_value="127.0.0.1"):
            send_account_email(user.pk, True)
        return mail.outbox[0].body

    def test_admin_gets__admin_welcome(self):
        body = self.prepare_test_user("admin", is_superuser=True)
        self.assertIn("Welcome to our Team, admin!", body)

    def test_superuser_without_staff_flag__gets_admin_welcome(self):
        body = self.prepare_test_user("root", is_superuser=True, is_staff=False)
        self.assertIn("Welcome to our Team, admin!", body)

    def test_manager_group_wins_over_company_flag(self):
        body = self.prepare_test_user(
            "manager",
            groups=(settings.MANAGER_GROUP, settings.DISTRIBUTOR_GROUP),
            is_company=True, company_name="Acme Test Ltd.",
        )
        self.assertIn("Welcome to our Team, manager!", body)

    def test_distributor_group_gets_distributor_welcome(self):
        body = self.prepare_test_user("distributor", groups=(settings.DISTRIBUTOR_GROUP,))
        self.assertIn(
            "We're glad to welcome you as a distributor to our company!", body
        )

    def test_plain_staff_gets_generic_welcome(self):
        body = self.prepare_test_user("staff")
        self.assertIn("Welcome to our Team!", body)

    def test_company_flag_without_group_gets_generic_welcome(self):
        body = self.prepare_test_user(
            "company", is_company=True, company_name="Solo Company Ltd."
        )
        self.assertIn("Welcome to our Team!", body)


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
