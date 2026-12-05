from django.conf import settings
from django.contrib.auth.models import Group
from django.test import TestCase
from model_bakery import baker

from accounts.models import User
from products.models import Product


class PublicApiTests(TestCase):
    def test_products_list_is_public(self):
        baker.make(Product, code="A01", name="Public App")
        response = self.client.get("/api/products/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("products", response.json())

    def test_products_post_is_forbidden_for_anonymous(self):
        response = self.client.post(
            "/api/products/", {"code": "B02", "name": "Anonymous product"}
        )
        self.assertEqual(response.status_code, 403)

    def test_customers_list_requires_authentication(self):
        response = self.client.get("/api/customers/")
        self.assertEqual(response.status_code, 403)

    def test_license_validate_status_codes(self):
        response = self.client.get("/api/licenses/validate/")
        self.assertEqual(response.status_code, 400)

        response = self.client.get("/api/licenses/validate/?sn=SN-1&product=A01")
        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.json()["valid"])


class ProductWritePermissionTests(TestCase):
    payload = {"code": "B02", "name": "Acme Stock Keeper"}

    @classmethod
    def setUpTestData(cls):
        cls.staff = baker.make(
            User, username="staff", email="staff@example.com",
            is_staff=False, is_superuser=False, is_company=False,
        )
        cls.distributor = baker.make(
            User, username="distributor", email="distributor@example.com",
            is_staff=False, is_superuser=False, is_company=False,
        )
        cls.distributor.groups.add(
            Group.objects.get(name=settings.DISTRIBUTOR_GROUP)
        )
        cls.manager = baker.make(
            User, username="manager", email="manager@example.com",
            is_staff=False, is_superuser=False, is_company=False,
        )
        cls.manager.groups.add(Group.objects.get(name=settings.MANAGER_GROUP))

    def test_plain_staff_cannot_write_products(self):
        self.client.force_login(self.staff)
        response = self.client.post("/api/products/", self.payload)
        self.assertEqual(response.status_code, 403)
        self.assertFalse(Product.objects.filter(code="B02").exists())

    def test_distributor_cannot_write_products(self):
        self.client.force_login(self.distributor)
        response = self.client.post("/api/products/", self.payload)
        self.assertEqual(response.status_code, 403)
        self.assertFalse(Product.objects.filter(code="B02").exists())

    def test_manager_creates_then_updates_product(self):
        self.client.force_login(self.manager)
        response = self.client.post("/api/products/", self.payload)
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Product.objects.filter(code="B02").exists())

        response = self.client.post(
            "/api/products/", {**self.payload, "name": "Updated Product"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Product.objects.get(code="B02").name, "Updated Product")
