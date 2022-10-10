from django.test import TestCase

from config import settings
from .models import User
from products.views import CreateProductAPIView
from rest_framework.test import force_authenticate
from products.models import Category, Product
from rest_framework.test import APIRequestFactory
from . import views

class ViewTest(TestCase):
    factory = APIRequestFactory()

    def test_amount_of_ads(self):
        simple_user = User.objects.create(email='test@mail.com')
        Category.objects.create(name='category')
        for i in range(int(settings.ADS_LIMIT)):
            create_prod_request = self.factory.post('products/create_product/', {
                'category': 2,
                'manufacturer': 'TestManufacturer',
                'name': 'Test-AK',
                'price': 25000,
                'description': 'test kalash',
                'location': 'Orel',
                "parent_product": None
            }, format="json")
            force_authenticate(create_prod_request, user=simple_user)
            view_create_prod = CreateProductAPIView.as_view()
            response_create_prod = view_create_prod(create_prod_request)
            if i == 5:
                self.assertEqual(response_create_prod.status_code, 402)
            else:
                self.assertEqual(response_create_prod.status_code, 201)

    def test_ads_of_premium_user(self):
        premium_user = User.objects.create(email='testpremium@mail.com', is_premium=True)
        Category.objects.create(name='category1')
        for i in range(int(settings.ADS_LIMIT)+10):
            create_prod_request = self.factory.post('products/create_product/', {
                'category': 1,
                'manufacturer': 'TestManufacturer',
                'name': 'Test-AK',
                'price': 25000,
                'description': 'test kalash',
                'location': 'Orel',
                "parent_product": None
            }, format="json")

            force_authenticate(create_prod_request, user=premium_user)
            view_create_prod = CreateProductAPIView.as_view()
            response_create_prod = view_create_prod(create_prod_request)
            self.assertEqual(response_create_prod.status_code, 201)

    def test_update_user(self):
        user = User.objects.create(email='testpremium@mail.com')
        update_user_request = self.factory.patch('clients/updateuser/', {
            "call_sign": "king"
        }, format="json")

        full_update_user_request = self.factory.patch('clients/updateuser/', {
            "call_sign": "king",
            "first_name": "Vasya",
            "last_name": "Petrov",
            "call_sign": "king",
            "tg": "tg",
            "vk": "vk",
            "city": "Moscow"
        }, format="json")
        force_authenticate(update_user_request, user=user)
        view_update_user = views.UpdateUserView.as_view()
        response_create_prod = view_update_user(update_user_request, pk=user.id)
        self.assertEqual(response_create_prod.status_code, 200)

        force_authenticate(full_update_user_request, user=user)
        view_full_update_user = views.UpdateUserView.as_view()
        response_update_prod = view_full_update_user(full_update_user_request, pk=user.id)
        self.assertEqual(response_update_prod.status_code, 200)


