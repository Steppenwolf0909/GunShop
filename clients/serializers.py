from rest_framework import serializers

from clients.models import Review, User
from products.models import History, Favorites
from products.serializers import ShortProductSerializer, HistorySerializer, FavoriteSerializer

class UserNameSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name']


class ReviewSerializer(serializers.ModelSerializer):
    user = UserNameSerializer()
    class Meta:
        model = Review
        fields = '__all__'


class SendReviewSerializer(serializers.ModelSerializer):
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
    # review = ReviewSerializer(many=True)
    rep = serializers.SerializerMethodField()

    def get_rep(self, obj):
        return obj.rep

    class Meta:
        model = User
        exclude = ('password', 'is_staff', 'is_active', 'groups', 'user_permissions', 'is_superuser')


class DetailUserYourselfSerializer(serializers.ModelSerializer):
    products = ShortProductSerializer(many=True)
    about_me_reviews = serializers.SerializerMethodField()
    history_user = HistorySerializer(many=True, required=False)
    # history_user = serializers.SerializerMethodField(required=False)
    favortie_user = FavoriteSerializer(many=True)

    rep = serializers.SerializerMethodField()

    def get_rep(self, obj):
        return obj.rep

    def get_about_me_reviews(self, obj):
        return ReviewSerializer(Review.objects.filter(recipient=obj), many=True).data

    # def get_history_user(self, obj):
    #     history=History.objects.filter(user=obj)
    #     print(history[2].product)
    #     return history

    class Meta:
        model = User
        exclude = ('password', 'is_staff', 'is_active', 'groups', 'user_permissions', 'is_superuser')


class DetailUserSerializer(serializers.ModelSerializer):
    products = ShortProductSerializer(many=True)
    reviews = serializers.SerializerMethodField()
    history_user = HistorySerializer(many=True)
    favortie_user = FavoriteSerializer(many=True)

    rep = serializers.SerializerMethodField()

    def get_rep(self, obj, **kwargs):
        return obj.rep

    def get_reviews(self, obj):
        return ReviewSerializer(Review.objects.filter(recipient=obj), many=True).data

    class Meta:
        model = User
        exclude = ('password', 'is_staff', 'is_active', 'groups', 'user_permissions', 'is_superuser')
