from datetime import timedelta
from urllib.request import urlopen

from celery import shared_task
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.utils import timezone

from licenses.models import License

UserModel = get_user_model()


def company_domain_ip() -> str:
    # Discover real IP
    with urlopen("http://checkip.amazonaws.com", timeout=5) as response:
        return response.read().decode().strip()


@shared_task
def send_account_email(user_id: int, is_created: bool) -> None:
    user = UserModel.objects.get(pk=user_id)

    if is_created:
        if user.is_superuser:
            welcome_message = "Welcome to our Team, admin!"
        elif user.has_perm("products.add_product"):
            welcome_message = "Welcome to our Team, manager!"
        elif user.has_perm("licenses.add_license") and not user.has_perm("licenses.change_license"):
            welcome_message = ("We're glad to welcome you as a distributor to our company! "
                               "We hope we'll do great business together.")
        else:
            welcome_message = "Welcome to our Team!"

        send_mail(
            subject="Your account has been created by administrator",
            message=f"Hello {user.username},\n{welcome_message}"
                    f"Your account has been created by administrator with your provided credentials.\n"
                    f"You can login now using: http://{company_domain_ip()}/accounts/login/\n"
                    f"You can change you profile details using top-right account menu.\n\n"
                    f"Regards, Acme team",
            from_email=settings.EMAIL_FROM,
            recipient_list=[user.email],
            fail_silently=False,
        )
    else:
        send_mail(
            subject="Your account has been updated",
            message=f"Hello {user.username},\n"
                    f"Your account info has been updated.\n"
                    f"You can check it using: http://{company_domain_ip()}/accounts/{user.pk}/account/\n"
                    f"Regards, Acme team",
            from_email=settings.EMAIL_FROM,
            recipient_list=[user.email],
            fail_silently=False,
        )


@shared_task
def global_expiration_check() -> None:
    today = timezone.localdate()
    after_two_weeks = today + timedelta(days=14)
    expiring_licenses = License.objects.filter(
        expiry_date__gte=today,
        expiry_date__lte=after_two_weeks,
    )
    if expiring_licenses.exists():
        text = '\n'.join(
            f"{l.customer.name} - {l.trial.app.name} - ID:{l.id} expires {l.expiry_date}"
            for l in expiring_licenses
        )
        send_mail(
            subject="Licenses expiring soon",
            message=f"Here is the list of expiring licenses:\n"
                    f"{text}\n"
                    f"Scheduled license check service",
            from_email=settings.EMAIL_FROM,
            recipient_list=[settings.EMAIL_FROM],
            fail_silently=False,
        )

