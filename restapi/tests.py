from django.test import TestCase
from model_bakery import baker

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
