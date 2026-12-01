from django.test import TestCase
from model_bakery import baker

from acme_licensing_api.utils import parse_trial_code
from customers.models import Customer
from licenses.models import License
from products.models import Product
from trials.models import Trial


class TrialCodeRoundTripTests(TestCase):
    def test_generator_round_trips_through_parser(self):
        product = baker.make(Product, code="A01", name="TestApp XXXXX")
        trial = baker.make(Trial, device_sn="SN-001", app=product)
        self.assertEqual(parse_trial_code(trial.trial_code), (product.code, trial.pk))

        customer = baker.make(Customer)
        license = baker.make(
            License, trial=trial, customer=customer, version="1.0.0"
        )
        self.assertEqual(license.check_code, trial.trial_code)
