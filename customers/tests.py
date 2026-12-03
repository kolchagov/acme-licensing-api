from django.contrib.auth import get_user_model
from django.test import TestCase
from model_bakery import baker

from customers.models import Customer

UserModel = get_user_model()


class CustomerPaginationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = baker.make(UserModel, username="staff", is_staff=True)
        baker.make(Customer, _quantity=26)

    def setUp(self):
        self.client.force_login(self.user)

    def test_list_is_paginated(self):
        response = self.client.get("/customers/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["is_paginated"])
        self.assertEqual(len(response.context["object_list"]), 10)
        self.assertEqual(response.context["paginator"].num_pages, 3)

    def test_second_page_has_remaining_objects(self):
        response = self.client.get("/customers/?page=2")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["object_list"]), 10)
