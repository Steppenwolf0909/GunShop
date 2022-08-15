import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('config')
app.config_from_object('django.conf:settings')

app.autodiscover_tasks()

# app.conf.beat_schedule = {
#     'send-report-every-single-minute': {
#         'task': 'config.tasks.send_view_count_report',
#         'schedule': crontab(),  # change to `crontab(minute=0, hour=0)` if you want it to run daily at midnight
#     },
# }