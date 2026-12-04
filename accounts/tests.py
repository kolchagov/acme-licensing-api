from django.conf import settings
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from accounts.models import User


class CompanyNameRuleTests(TestCase):
    def test_distributor_without_company_name_is_invalid(self):
        user = baker.prepare(User, is_company=True, company_name="")
        with self.assertRaises(ValidationError) as ctx:
            user.full_clean()
        self.assertIn("company_name", ctx.exception.message_dict)

    def test_distributor_with_company_name_is_valid(self):
        user = baker.make(User, is_company=True, company_name="Baker")

        user.full_clean()

    def test_create_user_without_company_name_is_rejected(self):
        with self.assertRaises(ValidationError):
            User.objects.create_user(username="acme", is_company=True, password="x")


class UserRoleTests(TestCase):
    def test_role_resolves_all_tiers(self):
        from django.contrib.auth.models import Group

        plain = baker.make(User, username="plain")
        self.assertEqual(plain.role, "staff")

        manager = baker.make(User, username="manager")
        manager.groups.add(Group.objects.get(name=settings.MANAGER_GROUP))
        self.assertEqual(manager.role, "manager")

        distributor = baker.make(User, username="distributor")
        distributor.groups.add(Group.objects.get(name=settings.DISTRIBUTOR_GROUP))
        self.assertEqual(distributor.role, "distributor")

        staff = baker.make(User, username="staff", is_staff=True)
        self.assertEqual(staff.role, "manager")


class LoginFlowTests(TestCase):
    def test_login_page_renders_and_login_redirects_home(self):
        User.objects.create_user(username="acme", password="x")
        response = self.client.get("/accounts/login/")
        self.assertContains(response, "Log in")
        response = self.client.post(
            "/accounts/login/", {"username": "acme", "password": "x"}
        )
        self.assertRedirects(response, reverse(settings.LOGIN_REDIRECT_URL))


class RoleAccessTests(TestCase):
    @classmethod
    def setUp(cls):
        cls.staff = baker.make(User, username="staff")
        cls.manager = baker.make(User, username="manager")
        cls.manager.groups.add(Group.objects.get(name=settings.MANAGER_GROUP))
        cls.distributor = baker.make(User, username="distributor")
        cls.distributor.groups.add(
            Group.objects.get(name=settings.DISTRIBUTOR_GROUP)
        )

    def test_product_create_is_manager_only(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get("/products/create/").status_code, 403)

        self.client.force_login(self.manager)
        self.assertEqual(self.client.get("/products/create/").status_code, 200)

    def test_exceptionlog_create_is_manager_only(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get("/exceptionlog/create/").status_code, 403)

        self.client.force_login(self.manager)
        self.assertEqual(self.client.get("/exceptionlog/create/").status_code, 200)

    def test_trials_are_hidden_from_distributors(self):
        self.client.force_login(self.distributor)
        self.assertEqual(self.client.get("/trials/").status_code, 403)

        self.client.force_login(self.staff)
        self.assertEqual(self.client.get("/trials/").status_code, 200)
