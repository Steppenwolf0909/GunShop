import required
# import serializer as serializer
from rest_framework import serializers

from clients.models import Review, User
from products.models import History, Favorites, Product
from products.serializers import ShortProductSerializer, ShortProductWithStatusSerializer, PhotoSerializer


class UserNameSerializer(serializers.ModelSerializer):
    avatar = serializers.SerializerMethodField()

    def get_avatar(self, obj):
        if not obj.avatar:
            return ''
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(obj.avatar.url)

    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'avatar']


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
    about_user_reviews = serializers.SerializerMethodField()

    def get_rep(self, obj):
        return obj.rep

    def get_about_user_reviews(self, obj):
        return ReviewSerializer(Review.objects.filter(recipient=obj), many=True,
                                context={"request": self.context["request"]}).data

    class Meta:
        model = User
        exclude = ('password', 'is_staff', 'is_active', 'groups', 'user_permissions', 'is_superuser')


class UpdateUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        exclude = ('email', 'password', 'is_staff', 'is_active', 'groups', 'user_permissions',
                   'is_superuser', 'date_joined', 'is_premium', 'ads_count')


class DetailUserYourselfSerializer(serializers.ModelSerializer):
    products = ShortProductSerializer(many=True)
    about_me_reviews = serializers.SerializerMethodField()
    history_products = serializers.SerializerMethodField()
    favortie_products = serializers.SerializerMethodField()
    vk = serializers.SerializerMethodField()
    tg = serializers.SerializerMethodField()
    city = serializers.SerializerMethodField()
    call_sign = serializers.SerializerMethodField()
    avatar = serializers.SerializerMethodField()

    rep = serializers.SerializerMethodField()

    def get_rep(self, obj):
        return obj.rep

    def get_about_me_reviews(self, obj):
        return ReviewSerializer(Review.objects.filter(recipient=obj), many=True,
                                context={"request": self.context["request"]}).data

    def get_history_products(self, obj):
        histories = History.objects.select_related('product').filter(user=obj)
        searching_prods = [history.product.id for history in histories]
        searching_prods = list(set(searching_prods))
        prods = Product.objects.filter(id__in=searching_prods, status='Active')
        return HistoryFavouriteProductSerializer(prods, many=True,
                                                 context={"request": self.context["request"]}).data

    def get_favortie_products(self, obj):
        favourites = Favorites.objects.select_related('product').filter(user=obj)
        searching_prods = [favourite.product.id for favourite in favourites]
        searching_prods = list(set(searching_prods))
        prods = Product.objects.filter(id__in=searching_prods, status='Active')
        return HistoryFavouriteProductSerializer(prods, many=True,
                                                 context={"request": self.context["request"]}).data

    def get_vk(self, obj):
        if not obj.vk:
            return ''
        return obj.vk

    def get_tg(self, obj):
        if not obj.tg:
            return ''
        return obj.tg

    def get_city(self, obj):
        if not obj.city:
            return ''
        return obj.city

    def get_call_sign(self, obj):
        if not obj.call_sign:
            return ''
        return obj.call_sign

    def get_avatar(self, obj):
        if not obj.avatar:
            return ''
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(obj.avatar.url)

    class Meta:
        model = User
        exclude = ('password', 'is_staff', 'is_active', 'groups', 'user_permissions', 'is_superuser')


class DetailUserSerializer(serializers.ModelSerializer):
    products = ShortProductSerializer(many=True)
    reviews = serializers.SerializerMethodField()
    rep = serializers.SerializerMethodField()
    avatar = serializers.SerializerMethodField()

    def get_rep(self, obj, **kwargs):
        return obj.rep

    def get_reviews(self, obj):
        return ReviewSerializer(Review.objects.filter(recipient=obj), many=True).data
    
    def get_avatar(self, obj):
        if not obj.avatar:
            return ''
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(obj.avatar.url)

    class Meta:
        model = User
        exclude = ('password', 'is_staff', 'is_active', 'groups', 'user_permissions', 'is_superuser')


class HistoryFavouriteProductSerializer(serializers.ModelSerializer):
    photo = PhotoSerializer(many=True)
    user = serializers.SerializerMethodField()
    is_favourite = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ('id', 'name', 'manufacturer', 'price', 'location', 'photo', 'views_count',
                  'created', 'status', 'user', 'is_favourite')

    def get_user(self, obj):
        return UserNameSerializer(obj.user, context={"request": self.context["request"]}).data

    def get_is_favourite(self, obj):
        favourite = Favorites.objects.filter(product=obj, user=self.context["request"].user)
        if list(favourite):
            return True
        return False
