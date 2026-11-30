from django.contrib.auth import get_user_model
from django.test import TestCase

from customers.models import Customer

UserModel = get_user_model()


class CustomerPaginationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = UserModel.objects.create_user(username="staff", password="x", is_staff=True)
        Customer.objects.bulk_create(
            [
                Customer(
                    name=f"Customer {i:02d}",
                    contact_person="Contact Person",
                    uic=f"{100000000 + i}",
                    phone="+359888123456",
                    email=f"c{i}@example.com",
                )
                for i in range(26)
            ]
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_list_is_paginated(self):
        response = self.client.get("/customers/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["is_paginated"])
        self.assertEqual(len(response.context["object_list"]), 25)
        self.assertEqual(response.context["paginator"].num_pages, 2)

    def test_second_page_has_remaining_objects(self):
        response = self.client.get("/customers/?page=2")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["object_list"]), 1)
