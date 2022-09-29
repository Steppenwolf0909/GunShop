from django.test import TestCase


from rest_framework.test import APIRequestFactory
from authorization.views import ConfirmMail, CheckMail
from .models import Mail_verification
from clients.models import User
from rest_framework_simplejwt.views import TokenObtainPairView


class ViewTest(TestCase):
    factory = APIRequestFactory()
    test_mail = 'Steppenwolf093@gmail.com'

    def test_authorization(self):
        view_check = CheckMail.as_view()
        view_check(self.factory.post('auth/check_mail/', {'mail': self.test_mail}))
        mail_verif = Mail_verification.objects.all().last()
        confirm_mail_request = self.factory.post('auth/confirm_mail/', {
            'mail': self.test_mail,
            'code': mail_verif.code,
        })
        view_confirm_mail = ConfirmMail.as_view()
        response = view_confirm_mail(confirm_mail_request)
        user = User.objects.all().last()
        self.assertEqual(user.email, self.test_mail)
        self.assertEqual(response.content.decode("utf-8"), '{"message": "Mail confirmed"}')

        login_request = self.factory.post('auth/login/', {
            'email': self.test_mail,
            "password": mail_verif.code,
        })
        view_login = TokenObtainPairView.as_view()
        login_response = view_login(login_request)
        self.assertEqual(login_response.status_code, 200)


    def test_mail_sending(self):
        from django.core import mail
        from config.settings import EMAIL_HOST_USER

        mail.send_mail('Email sending test', 'Test message',
                       EMAIL_HOST_USER, [self.test_mail],
                       fail_silently=False)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].subject, 'Email sending test')


