import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE',
                      'config.settings')
from celery import Celery
from config.settings import EMAIL_HOST_USER
from django.core import mail
app = Celery('celery')

app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()


@app.task(name="send_db_mail")
def send_async_mail(templ, recipient, context):
    mail.send_mail(templ, context, EMAIL_HOST_USER, [recipient], fail_silently=False)

