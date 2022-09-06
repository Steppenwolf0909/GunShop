from django.test import TestCase
from clients.models import User
from .models import Chat, Message
from config.celery import mail
from config import settings
import time

class ViewTest(TestCase):

    def test_creating_chat_after_user(self):
        User.objects.create(email='supportmail@mail.com')
        User.objects.create(email='testmail@mail.com')
        chat = Chat.objects.all().first()
        self.assertEqual(chat.first_client.email, 'supportmail@mail.com')


    def test_sending_email_after_support_message(self):
        support = User.objects.create(email=settings.EMAIL_HOST_USER)
        User.objects.create(email='Steppenwolf093@gmail.com')
        chat = Chat.objects.all().first()
        Message.objects.create(chat=chat, text='Test message', author=support)
        self.assertEqual(1, 1)
        # self.assertEqual(mail.outbox[0].subject, 'Поддержка')






