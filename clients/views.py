from rest_framework import permissions
from rest_framework.viewsets import generics

from . import serializers
from products import serializers as product_serializers
# Create your views here.
from .models import User, Review
from products.models import Product
from products.serializers import ShortProductWithStatusSerializer
from django.core.cache import cache
from django.conf import settings
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator
from django.core import serializers as core_serializers
from django.http import HttpResponse


class RetriveUpdateUserView(generics.RetrieveUpdateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = serializers.UserSerializer
    queryset = User.objects.all()


# class ListUserView(generics.ListAPIView):
#     serializer_class = serializers.UserSerializer
#     queryset = User.objects.all()


class GetUserProductsView(generics.ListAPIView):
    serializer_class = ShortProductWithStatusSerializer

    def get_queryset(self):
        return Product.objects.filter(user_id=self.kwargs['pk'])


class CreateReviewView(generics.CreateAPIView):
    serializer_class = serializers.ReviewSerializer
    queryset = Review.objects.all()


class GetDetailUser(generics.RetrieveAPIView):
    serializer_class = serializers.DetailUserSerializer
    queryset = User.objects.all()