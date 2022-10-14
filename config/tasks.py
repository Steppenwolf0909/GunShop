from products.models import Product, Statistic
from .celery import app
import datetime
from clients.models import User


@app.task
def calculate_views():
    today = datetime.datetime.now()
    yesterday = today - datetime.timedelta(1)
    last_week = today - datetime.timedelta(7)
    last_month = today - datetime.timedelta(30)

    all_prods = Product.objects.filter(views_count__gt=0)
    prods_per_day = Product.objects.filter(views_count__gt=0, created__gte=yesterday)
    prods_per_week = Product.objects.filter(views_count__gt=0, created__gte=last_week)
    prods_per_month = Product.objects.filter(views_count__gt=0, created__gte=last_month)
    users_all = User.objects.all()
    print(users_all)
    users_per_day = User.objects.filter(date_joined__gte=yesterday)
    users_per_week = User.objects.filter(date_joined__gte=last_week)
    users_per_month = User.objects.filter(date_joined__gte=last_month)
    Statistic.objects.create(
        views_all=sum_views(all_prods),
        views_per_day=sum_views(prods_per_day),
        views_per_week=sum_views(prods_per_week),
        views_per_month=sum_views(prods_per_month),
        users_all=len(users_all),
        users_per_day=len(users_per_day),
        users_per_week=len(users_per_week),
        users_per_month=len(users_per_month),
    )


def sum_views(prods):
    summary = 0
    for pr in prods:
        summary += pr.views_count
    return summary

