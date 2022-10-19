import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE',
                      'config.settings')
from celery import Celery
from config.settings import EMAIL_HOST_USER
from django.core import mail
from celery.schedules import crontab
app = Celery('celery')

app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()


@app.task(name="send_db_mail")
def send_async_mail(sub, html_message, plain_msg, recipient):
    mail.send_mail(sub, plain_msg, EMAIL_HOST_USER, [recipient], html_message=html_message, fail_silently=False)

app.conf.beat_schedule = {
    'calculate_views': {
        'task': 'config.tasks.calculate_views',
        'schedule': crontab(minute=0, hour=0),
    },
}
