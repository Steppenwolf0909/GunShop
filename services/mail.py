import random

from django.http import JsonResponse
from rest_framework import status

from authorization import models
from config.celery import send_async_mail


def send_mail_code(user):
    try:
        code = random.randint(1000, 9999)
        user.set_password(str(code))
        user.save()
        # from django.core.mail import send_mail
        # print(send_mail('code', code, 'postmanpechkin11@gmail.com', 'steppenwolf093@gmail.com', fail_silently=False))
        send_async_mail.delay('code', user.email, str(code))
    except Exception:
        return JsonResponse(
            dict(
                message='Error, Message not sent'
            ),
            status=status.HTTP_400_BAD_REQUEST
        )


def check_mail(mail):
    try:
        code = random.randint(1000, 9999)
        new_verify = models.Mail_verification(code=code, mail=mail)
        new_verify.save()
        send_async_db_mail.delay('code', mail, {'code': code})
    except Exception:
        return JsonResponse(
            dict(
                message='Error, Message not sent'
            ),
            status=status.HTTP_400_BAD_REQUEST
        )


def success_verify_email(email):
    try:
        send_async_db_mail.delay('success-email-verify', email, {'text': 'Your mail successfully verified'})
    except Exception:
        return JsonResponse(
            dict(
                message='Error, Message not sent'
            ),
            status=status.HTTP_400_BAD_REQUEST
        )
