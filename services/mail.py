import random

from django.http import JsonResponse
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from rest_framework import status

from authorization import models
from config.celery import send_async_mail


def send_mail_code(user):
    try:
        code = random.randint(1000, 9999)
        user.set_password(str(code))
        user.save()
        html_message = render_to_string('code.html', {'code': code})
        plain_message = strip_tags(html_message)
        send_async_mail.delay('Кодик для входа', html_message, plain_message, user.email)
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
        html_message = render_to_string('mail_verification.html', {'code': code})
        plain_message = strip_tags(html_message)
        send_async_mail.delay('Подтверждение регистрации', html_message, plain_message, mail)
    except Exception:
        return JsonResponse(
            dict(
                message='Error, Message not sent'
            ),
            status=status.HTTP_400_BAD_REQUEST
        )


def success_verify_email(email):
    try:
        html_message = render_to_string('mail_success_verification.html')
        plain_message = strip_tags(html_message)
        send_async_mail.delay('Почта успешно подтверждена', html_message, plain_message, email)
    except Exception:
        return JsonResponse(
            dict(
                message='Error, Message not sent'
            ),
            status=status.HTTP_400_BAD_REQUEST
        )


def send_notification(mail_reciever):
    try:
        send_async_mail.delay('Поддержка', mail_reciever, 'Вам поступило сообщение!')
    except Exception:
        return JsonResponse(
            dict(
                message='Error, Message not sent'
            ),
            status=status.HTTP_400_BAD_REQUEST
        )
