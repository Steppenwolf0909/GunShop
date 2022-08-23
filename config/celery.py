import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE',
                      'config.settings')
from celery import Celery
import config.settings
from config.settings import EMAIL_HOST_USER

app = Celery('celery')

app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()


@app.task(name="send_db_mail")
def send_async_mail(templ, recipient, context):
    from django.core.mail import send_mail
    send_mail(templ, context, EMAIL_HOST_USER, [recipient], fail_silently=False)

