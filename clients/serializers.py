import required
import serializer as serializer
from rest_framework import serializers

from clients.models import Review, User
from products.models import History, Favorites, Product
from products.serializers import ShortProductSerializer, ShortProductWithStatusSerializer

class UserNameSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'avatar']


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
    rep = serializers.SerializerMethodField()

    def get_rep(self, obj):
        return obj.rep

    class Meta:
        model = User
        exclude = ('password', 'is_staff', 'is_active', 'groups', 'user_permissions', 'is_superuser')


class UpdateUserSerializer(serializers.ModelSerializer):
    email = serializers.CharField(required=False, max_length=100)
    first_name = serializers.CharField(required=False, max_length=100)
    last_name = serializers.CharField(required=False, max_length=100)
    avatar = serializers.ImageField(required=False)
    call_sign = serializers.CharField(required=False, max_length=100)
    tg = serializers.CharField(required=False, max_length=100)
    vk = serializers.CharField(required=False, max_length=100)
    city = serializers.CharField(required=False, max_length=100)


class DetailUserYourselfSerializer(serializers.ModelSerializer):
    products = ShortProductSerializer(many=True)
    about_me_reviews = serializers.SerializerMethodField()
    history_products = serializers.SerializerMethodField()
    favortie_products = serializers.SerializerMethodField()

    rep = serializers.SerializerMethodField()

    def get_rep(self, obj):
        return obj.rep

    def get_about_me_reviews(self, obj):
        return ReviewSerializer(Review.objects.filter(recipient=obj), many=True).data

    def get_history_products(self, obj):
        histories = History.objects.filter(user=obj)
        prods = []
        for history in histories:
            prod = Product.objects.filter(id=history.product.id, status='Active')
            if list(prod):
                prods.append(prod.first())
        return ShortProductWithStatusSerializer(prods, many=True).data

    def get_favortie_products(self, obj):
        favourites = Favorites.objects.filter(user=obj)
        prods = []
        for favorite in favourites:
            prod = Product.objects.filter(id=favorite.product.id, status='Active')
            if list(prod):
                prods.append(prod.first())
        return ShortProductWithStatusSerializer(prods, many=True).data

    class Meta:
        model = User
        exclude = ('password', 'is_staff', 'is_active', 'groups', 'user_permissions', 'is_superuser')


class DetailUserSerializer(serializers.ModelSerializer):
    products = ShortProductSerializer(many=True)
    reviews = serializers.SerializerMethodField()
    rep = serializers.SerializerMethodField()

    def get_rep(self, obj, **kwargs):
        return obj.rep

    def get_reviews(self, obj):
        return ReviewSerializer(Review.objects.filter(recipient=obj), many=True).data


    class Meta:
        model = User
        exclude = ('password', 'is_staff', 'is_active', 'groups', 'user_permissions', 'is_superuser')
