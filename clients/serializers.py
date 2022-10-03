from rest_framework import serializers

from clients.models import Review, User
from products.serializers import ShortProductSerializer, HistorySerializer, FavoriteSerializer


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        exclude = ('user',)


class SimpleUserSerializer(serializers.ModelSerializer):  # для отображения в карточках товаров
    rep = serializers.SerializerMethodField()
    review = ReviewSerializer(many=True)

    def get_rep(self, obj):
        return obj.rep

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'call_sign', 'avatar', 'rep', 'review', 'city')


class UserSerializer(serializers.ModelSerializer):
    products = ShortProductSerializer(many=True)
    review = ReviewSerializer(many=True)
    rep = serializers.SerializerMethodField()

    def get_rep(self, obj):
        return obj.rep

    class Meta:
        model = User
        exclude = ('password', 'is_staff', 'is_active', 'groups', 'user_permissions', 'is_superuser')


class DetailUserSerializer(serializers.ModelSerializer):
    products = ShortProductSerializer(many=True)
    review = ReviewSerializer(many=True)
    history_user = HistorySerializer(many=True)
    favortie_user = FavoriteSerializer(many=True)

    rep = serializers.SerializerMethodField()

    def get_rep(self, obj):
        return obj.rep

    class Meta:
        model = User
        exclude = ('password', 'is_staff', 'is_active', 'groups', 'user_permissions', 'is_superuser')
