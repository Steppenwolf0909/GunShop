import required

from . import serializers as products_serializers
from clients import serializers as clients_serializers
from rest_framework import serializers
from . import models as prodcts_models

class DetailProductsSerializer(serializers.ModelSerializer):
    photo = products_serializers.PhotoSerializer(many=True)
    parent_product = products_serializers.ShortProductSerializer()
    category = products_serializers.CategorySerializer()
    valueassets = products_serializers.ValueAssetsSerializer(many=True)
    user = clients_serializers.UserSerializer()

    class Meta:
        model = prodcts_models.Product
        fields = '__all__'


class CreateProductSerializer(serializers.ModelSerializer):
    parent_product = products_serializers.ShortProductSerializer()
    category = products_serializers.CategorySerializer()
    valueassets = products_serializers.ValueAssetsSerializer(many=True)
    user = clients_serializers.UpdateUserSerializer()

    class Meta:
        model = prodcts_models.Product
        fields = '__all__'