from rest_framework import serializers

from clients.models import Review, User
from products.serializers import ShortProductSerializer, HistorySerializer, FavoriteSerializer


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ('__all__')


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        exclude = ('password', 'is_staff', 'is_active', 'groups', 'user_permissions', 'is_superuser')


class DetailUserSerializer(serializers.ModelSerializer):
    products = ShortProductSerializer(many=True)
    history_product = HistorySerializer(many=True)
    favorite_product = FavoriteSerializer(many=True)
    review = ReviewSerializer()

    class Meta:
        model = User
        exclude = ('password', 'is_staff', 'is_active', 'groups', 'user_permissions', 'is_superuser',)
