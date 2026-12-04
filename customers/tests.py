from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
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


class DistributorOwnershipTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.distributor = baker.make(UserModel, username="distributor")
        cls.distributor.groups.add(
            Group.objects.get(name=settings.DISTRIBUTOR_GROUP)
        )
        cls.other = baker.make(UserModel, username="other")
        cls.own = baker.make(
            Customer, name="Own Customer", uic="111111111", owner=cls.distributor
        )
        cls.foreign = baker.make(
            Customer, name="Foreign Customer", uic="222222222", owner=cls.other
        )

    def setUp(self):
        self.client.force_login(self.distributor)

    def test_update_foreign_customer_is_forbidden(self):
        response = self.client.get(f"/customers/{self.foreign.pk}/update")
        self.assertEqual(response.status_code, 403)

    def test_delete_foreign_customer_is_forbidden(self):
        response = self.client.post(f"/customers/{self.foreign.pk}/delete")
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Customer.objects.filter(pk=self.foreign.pk).exists())

    def test_list_shows_only_own_customers(self):
        response = self.client.get("/customers/")
        self.assertEqual(response.status_code, 200)
        names = [customer.name for customer in response.context["object_list"]]
        self.assertEqual(names, ["Own Customer"])
