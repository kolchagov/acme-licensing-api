from django.test import SimpleTestCase

from acme_licensing_api.utils import luhn_checksum, is_luhn_valid, parse_trial_code
from acme_licensing_api.validators import app_version_validator
from django.core.exceptions import ValidationError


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
