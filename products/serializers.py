import required
from rest_framework import serializers
from . import models


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Product
        fields = '__all__'


class PhotoSerializer(serializers.ModelSerializer):
    file = serializers.SerializerMethodField()

    # url = serializers.CharField(source='get_absolute_url', read_only=True)
    class Meta:
        model = models.Photo
        exclude = ('product',)

    def get_file(self, obj):
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(obj.file.url)


class ShortProductSerializer(serializers.ModelSerializer):
    photo = PhotoSerializer(many=True)
    is_favourite = serializers.SerializerMethodField()

    def get_is_favourite(self, obj):
        if self.context['request'].user.is_anonymous:
            return False
        favourite = models.Favorites.objects.filter(product=obj, user=self.context['request'].user)
        if list(favourite):
            return True
        else:
            return False

    class Meta:
        model = models.Product
        fields = ('id', 'name', 'manufacturer', 'price', 'location', 'photo', 'views_count',
                  'created', 'status', 'is_favorite')


class AllProductSerializer(ShortProductSerializer):
    is_favourite = serializers.SerializerMethodField()

    class Meta:
        model = models.Product
        fields = ShortProductSerializer.Meta.fields + ('is_favourite',)

    def get_is_favourite(self, obj):
        if self.context['request'].user.is_anonymous:
            return False
        favourite = models.Favorites.objects.filter(product=obj, user=self.context['request'].user)
        if list(favourite):
            return True
        else:
            return False


class ShortProductWithStatusSerializer(ShortProductSerializer):
    class Meta:
        model = models.Product
        fields = ShortProductSerializer.Meta.fields + ('status',)


class ParentCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Category
        fields = ('id', 'name')


class CategorySerializer(serializers.ModelSerializer):
    parent_category = ParentCategorySerializer(many=False)

    class Meta:
        model = models.Category
        fields = '__all__'


class DataTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.AssetsDataType
        fields = '__all__'


class AssetsSerializer(serializers.ModelSerializer):
    data_type = DataTypeSerializer()

    class Meta:
        model = models.Asset
        fields = '__all__'


class ValueAssetsSerializer(serializers.ModelSerializer):
    asset = AssetsSerializer()

    class Meta:
        model = models.ValueAsset
        fields = '__all__'


class ProductCardSerializer(serializers.Serializer):
    assets = serializers.JSONField(required=False)
    category = serializers.PrimaryKeyRelatedField(queryset=models.Category.objects.all(), required=False)
    manufacturer = serializers.CharField(required=False, max_length=200, allow_blank=True, allow_null=True)
    name = serializers.CharField(required=False, max_length=200)
    price = serializers.IntegerField(required=False)
    description = serializers.CharField(required=False, max_length=2000, allow_blank=True, allow_null=True)
    location = serializers.CharField(required=False, max_length=200)
    parent_product = serializers.PrimaryKeyRelatedField(queryset=models.Product.objects.all(), required=False,
                                                        allow_null=True)


class AssetTemplateSerializer(serializers.ModelSerializer):
    asset = AssetsSerializer()

    class Meta:
        model = models.AssetTemplate
        exclude = ('category',)


class AddingPhotoSerializer(serializers.ModelSerializer):
    file = serializers.ImageField(required=True)
    product = serializers.PrimaryKeyRelatedField(queryset=models.Product.objects.all(), required=True)

    class Meta:
        model = models.Photo
        fields = '__all__'


class FilterSerializer(serializers.Serializer):
    filterBy = serializers.CharField(required=False)
    filterType = serializers.CharField(required=False)
    arrayFilterType = serializers.ListField(child=serializers.CharField(), required=False)


class SearchingSerializer(serializers.Serializer):
    # sortBy = serializers.CharField(required=False)
    filters = FilterSerializer(many=True, required=False)


class FavoriteSerializer(serializers.ModelSerializer):
    product = ShortProductWithStatusSerializer()

    class Meta:
        model = models.Favorites
        exclude = ('user',)


class CreateFavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Favorites
        exclude = ('user',)


class HistorySerializer(serializers.ModelSerializer):
    product = ShortProductWithStatusSerializer()

    class Meta:
        model = models.History
        fields = '__all__'
