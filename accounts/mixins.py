from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.mixins import PermissionRequiredMixin as DjangoPermissionRequiredMixin

# staff user get these:
BASELINE_PERMISSIONS = frozenset({
    "customers.add_customer", "customers.change_customer",
    "customers.delete_customer", "customers.view_customer",
    "licenses.add_license", "licenses.change_license",
    "licenses.delete_license", "licenses.view_license",
    "trials.add_trial", "trials.change_trial",
    "trials.delete_trial", "trials.view_trial",
    "products.view_product",
    "exceptionlog.view_exceptionlog",
})


def has_perm(user, perm):
    if not user.is_authenticated:
        return False
    return user.has_perm(perm) or (
        not user.groups.exists() and perm in BASELINE_PERMISSIONS
    )


class PermissionRequiredMixin(LoginRequiredMixin, DjangoPermissionRequiredMixin):

    def has_permission(self):
        return all(
            has_perm(self.request.user, perm)
            for perm in self.get_permission_required()
        )


class OwnerPermissionMixin(PermissionRequiredMixin):
    #distributors

    owner_bypass_permission = "customers.add_customer"

    def has_permission(self):
        if super().has_permission():
            return True
        if not has_perm(self.request.user, self.owner_bypass_permission):
            return False
        return self.get_object().owner_id == self.request.user.pk
