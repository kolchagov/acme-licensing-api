import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'acme_licensing_api.settings')

app = Celery('acme_licensing_api')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks(['acme_licensing_api'])

# Daily at 11:00
app.conf.beat_schedule = {
    'global-expiration-check': {
        'task': 'acme_licensing_api.tasks.global_expiration_check',
        'schedule': crontab(hour=11, minute=0),
    },
}
