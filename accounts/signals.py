from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch.dispatcher import receiver, logger, Signal

from acme_licensing_api import tasks


account_updated = Signal()          # kwargs: user, reason
UserModel = get_user_model()


@receiver(post_save, sender=UserModel)
def queue_account_created(sender: UserModel, instance: UserModel, created: bool, **kwargs: dict) -> None:
    # only if created, update uses custom signal
    if created:
        transaction.on_commit(lambda: queue_task_async(instance, created))

def queue_task_async(instance: UserModel, is_created: bool) -> None:
    try:
        tasks.send_account_email.delay(instance.pk, is_created)
    except Exception as e:
        logger.error(f"Async mail send with celery failed: {e}")


@receiver(account_updated)
def queue_account_updated(sender, user, reason, **kwargs):
    transaction.on_commit(lambda: queue_task_async(user, False))