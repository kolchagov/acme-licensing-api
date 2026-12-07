from django.apps import AppConfig
from django.conf import settings
from django.db.models.signals import post_migrate

ALL_ACTIONS = ("add", "change", "delete", "view")

# group name -> [(app_label, model, allowed actions)]
PERMISSION_GROUPS = {
    settings.MANAGER_GROUP: [
        ("customers", "customer", ALL_ACTIONS),
        ("licenses", "license", ALL_ACTIONS),
        ("trials", "trial", ALL_ACTIONS),
        ("products", "product", ALL_ACTIONS),
        ("exceptionlog", "exceptionlog", ALL_ACTIONS),
    ],
    # Distributor: own customers in full, licenses without edit/delete, no trials.
    settings.DISTRIBUTOR_GROUP: [
        ("customers", "customer", ("add", "view")),
        ("licenses", "license", ("add", "view")),
        ("products", "product", ("view",)),
    ],
}


def create_permission_groups(**kwargs):
    from django.contrib.auth.models import Group, Permission

    for name, specs in PERMISSION_GROUPS.items():
        group, _ = Group.objects.get_or_create(name=name)
        perms = Permission.objects.none()
        for app_label, model, actions in specs:
            perms |= Permission.objects.filter(
                content_type__app_label=app_label,
                codename__in=[f"{action}_{model}" for action in actions],
            )
        group.permissions.set(perms)


class AccountsConfig(AppConfig):
    name = 'accounts'

    # use post_migrate signal to create/update app groups (sent after python manage.py migrate)
    def ready(self):
        post_migrate.connect(create_permission_groups)
        # account signals to process
        from accounts import signals
