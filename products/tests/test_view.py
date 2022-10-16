from django.test import TestCase
from rest_framework.test import APIRequestFactory
from rest_framework.test import force_authenticate
from products import models as products_models
from clients import models as cl_models
from products import views

class ViewTest(TestCase):
    factory = APIRequestFactory()

    @classmethod
    def setUpClass(self):
        super(ViewTest, self).setUpClass()
        self.simple_user = cl_models.User.objects.create(email='test@mail.com')
        self.premium_user = cl_models.User.objects.create(email='testpremium1@mail.com', is_premium=True)
        category = products_models.Category.objects.create(
            name='test_category',
            slug='_test_category',
            parent_category=None,
        )
        product=products_models.Product.objects.create(
            user=self.simple_user,
            category=category,
            manufacturer="LCT",
            name="AK-47",
            price=25000,
            description="best kalash",
            location="Rostov",
            parent_product=None,
            status='Active'
        )
        second_product = products_models.Product.objects.create(
            user=self.simple_user,
            category=category,
            manufacturer="LCT",
            name="AK-47",
            price=25000,
            description="best kalash",
            location="Rostov",
            parent_product=None,
            status='Active'
        )
        self.favourite=products_models.Favorites.objects.create(
            product=second_product,
            user=self.simple_user
        )


    def test_all_prods(self):
        request = self.factory.get('products/all/')
        force_authenticate(request, user=self.simple_user)
        view = views.ListProductsAPIView.as_view()
        response = view(request)
        al_active_prods = products_models.Product.objects.filter(status='Active')
        self.assertEqual(response.data[len(al_active_prods)-1]['is_favourite'], True)
        self.assertEqual(response.status_code, 200)

