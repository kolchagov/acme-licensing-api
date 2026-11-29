from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Single gate for the three company tiers.

    staff       - authenticated, no group: full customers/licenses/trials,
                  read-only products/exceptions
    manager     - staff access plus write everywhere
    distributor - read everything, write own customers, licenses without edit

    Set `roles` (who may open the view); add `distributor_owner_only = True`
    on update/delete views to keep distributors to their own customers.
    """

    roles = ("manager", "staff", "distributor")

    def test_func(self):
        role = self.request.user.role
        if role not in self.roles:
            return False
        # distributors may only touch customers they own
        if role == "distributor" and getattr(self, "distributor_owner_only", False):
            return self.get_object().owner_id == self.request.user.pk
        return True
