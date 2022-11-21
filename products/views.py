from io import BytesIO

from django.db.models import Q
from django_filters import rest_framework as djfilters
from rest_framework import filters as sFilters
from rest_framework import permissions
from rest_framework import status
from rest_framework import views
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.viewsets import generics

from .permissions import IsProductOwner, IsProductPhotoOwner
from . import filters
from . import models
from . import serializers
from . import pr_cl_serializers
from config import settings
from django.core.cache import cache


class PagesPagination(PageNumberPagination):
    page_size = 10


class SearchResultsView(generics.ListAPIView):
    pagination_class = PagesPagination
    queryset = models.Product.objects.filter(status='Active')
    model = models.Product
    serializer_class = serializers.ShortProductSerializer
    filter_backends = [sFilters.SearchFilter]
    search_fields = ['name', 'description', 'manufacturer', 'category__name']


class FilterResultsView(generics.ListAPIView):
    pagination_class = PagesPagination
    queryset = models.Product.objects.filter(status='Active')
    model = models.Product
    serializer_class = serializers.ShortProductSerializer
    filter_backends = [djfilters.DjangoFilterBackend, sFilters.OrderingFilter]
    filterset_class = filters.FilterProducts
    ordering_fields = '__all__'
    ordering = ['name']

    def get_queryset(self):
        serializer = serializers.SearchingSerializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        query_list = models.ValueAsset.objects.all().values_list('product__id', flat=True)
        try:
            filters = serializer.validated_data['filters']
            if filters:
                for f in filters:
                    if 'max_' in f['filterBy']:
                        filter_list = (Q(**{'asset__name': f['filterBy'].replace('max_', '')}) & Q(
                            **{'value__lte': f['filterType']}))
                    elif 'min_' in f['filterBy']:
                        filter_list = (Q(**{'asset__name': f['filterBy'].replace('min_', '')}) & Q(
                            **{'value__gte': f['filterType']}))
                    elif 'array_' in f['filterBy']:
                        filter_list = (Q(**{'asset__name': f['filterBy'].replace('array_', '')}) & Q(
                            **{'value__in': f['arrayFilterType']}))
                    else:
                        filter_list = (Q(**{'asset__name': f['filterBy']}) & Q(**{'value': f['filterType']}))
                    object_list = list(
                        models.ValueAsset.objects.filter(filter_list).values_list('product__id', flat=True))
                    query_list = [x for x in object_list if x in query_list]
                return models.Product.objects.filter(id__in=query_list, status='Active')
        except:
            pass
        return models.Product.objects.filter(status='Active')


class ListFavoriteAPIView(generics.ListAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = serializers.FavoriteSerializer

    def get_queryset(self):
        user = self.request.user
        return models.Favorites.objects.filter(user=user)


class CreateFavoriteAPIView(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    queryset = models.Favorites.objects.all()
    serializer_class = serializers.CreateFavoriteSerializer

    def perform_create(self, serializer):
        cache.delete('getself/' + str(self.request.user))
        cache.delete('products/all/' + str(self.request.user))
        product = models.Product.objects.filter(id=self.request.data["product"]).first()
        serializer.save(user=self.request.user, product=product)

    def create(self, request):
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response(str(e), status=status.HTTP_400_BAD_REQUEST)


class DeleteFavoriteAPIView(generics.DestroyAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = serializers.CreateFavoriteSerializer

    def get_queryset(self):
        queryset = models.Favorites.objects.filter(product__id=self.kwargs['pk'], user=self.request.user).first()
        return queryset

    def destroy(self, request, *args, **kwargs):
        cache.delete('getself/' + str(self.request.user))
        cache.delete('products/all/' + str(self.request.user))
        instance = self.get_queryset()
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)


class CreateProductAPIView(generics.GenericAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = serializers.ProductCardSerializer

    def post(self, request, *args, **kwargs):
        cache.delete('getself/' + str(self.request.user))
        cache.delete_many(keys=cache.keys('products/all/*'))
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        return update_or_create_product(serializer, request)


class UpdateProductAPIView(views.APIView):
    permission_classes = (permissions.IsAuthenticated, IsProductOwner)
    queryset = models.Product.objects.all()
    serializer_class = serializers.ProductCardSerializer

    def patch(self, request, pk):
        cache.delete_many(keys=cache.keys('getself/*'))
        cache.delete_many(keys=cache.keys('products/all/*'))
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        return update_or_create_product(serializer, request, pk)


def update_or_create_assets(assets, product):
    for k, value in assets.items():
        asset = models.Asset.objects.filter(slug=k).first()
        models.ValueAsset.objects.update_or_create(
            product=product,
            asset=asset,
            defaults={
                "asset": asset,
                "value": value,
                "product": product
            }
        )


def update_or_create_product(serializer, request, product_id=None):
    # try:
    if product_id is None:
        is_avalaible_add_product = increase_ads_count(request.user)
    else:
        is_avalaible_add_product = True
    if is_avalaible_add_product:
        product, created = models.Product.objects.update_or_create(
            id=product_id,
            defaults={
                "user": request.user,
                "manufacturer": serializer.validated_data['manufacturer'],
                "name": serializer.validated_data['name'],
                "price": serializer.validated_data['price'],
                "description": serializer.validated_data['description'],
                "category": serializer.validated_data['category'],
                "parent_product": serializer.validated_data['parent_product'],
                "location": serializer.validated_data['location'],
                "status": "On moderation"
            }
        )
        if created:
            for file in request.FILES.getlist('files'):
                models.Photo.objects.create(file=BytesIO(file.open()).read(), product=product)
        if 'assets' in serializer.validated_data:
            update_or_create_assets(serializer.validated_data['assets'], product)
        serializer = pr_cl_serializers.CreateProductSerializer(product, many=False)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    else:
        return Response('You have reached the limit of adding products (5)! Buy our premium subscription!',
                        status=status.HTTP_402_PAYMENT_REQUIRED)


# except:
#     return Response("Error in creating/updating product", status=status.HTTP_400_BAD_REQUEST)


def increase_ads_count(user):
    if (user.ads_count < int(settings.ADS_LIMIT)) | ((user.ads_count >= int(settings.ADS_LIMIT)) & (user.is_premium)):
        user.ads_count += 1
        user.save()
        return True
    return False


class DeleteProductAPIView(generics.DestroyAPIView):
    permission_classes = (permissions.IsAuthenticated, IsProductOwner)
    queryset = models.Product.objects.all()
    serializer_class = serializers.ProductSerializer

    def destroy(self, request, *args, **kwargs):
        cache.delete_many(keys=cache.keys('getself/*'))
        cache.delete_many(keys=cache.keys('products/all/*'))
        instance = self.get_object()
        return Response(self.perform_destroy(instance), status=status.HTTP_204_NO_CONTENT)


class ListProductsAPIView(generics.ListAPIView):
    pagination_class = PagesPagination
    permission_classes = (permissions.AllowAny,)
    serializer_class = serializers.AllProductSerializer
    queryset = models.Product.objects.filter(status='Active').order_by('-created')

    def list(self, request):
        cache_data = cache.get('products/all/' + str(request.user))
        if cache_data:
            page = self.paginate_queryset(cache_data)
            serializer = self.get_serializer(page, many=True, context={'request': request})
            return self.get_paginated_response(serializer.data)
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True, context={'request': request})
        cache.set('products/all/' + str(request.user), queryset)
        return self.get_paginated_response(serializer.data)


class DetailProductAPIView(generics.RetrieveAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = pr_cl_serializers.DetailProductsSerializer
    queryset = models.Product.objects.all()

    def retrieve(self, request, *args, **kwargs):
        cache.delete('getself/' + str(request.user))
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        owner = models.Product.objects.filter(user=request.user, id=kwargs['pk'])
        if not owner:
            history = models.History(product=instance, user=request.user)
            history.save()
        return Response(serializer.data)


class GetAssetTemplate(generics.GenericAPIView):
    def get(self, response, pk):
        queryset = models.AssetTemplate.objects.filter(category=pk)
        serializer_class = serializers.AssetTemplateSerializer(queryset, many=True)
        return Response(serializer_class.data, status=status.HTTP_200_OK)


class GetCategories(generics.ListAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = serializers.CategorySerializer
    queryset = models.Category.objects.all()


class AddPhotoAPIView(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated, IsProductOwner)
    queryset = models.Photo.objects.all()
    serializer_class = serializers.AddingPhotoSerializer

    def post(self, request, *args, **kwargs):
        cache.delete('getself/' + str(self.request.user))
        for key in cache.keys('products/all/*'):
            cache.delete(key)
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(status=status.HTTP_201_CREATED)


class DeletePhotoAPIView(generics.DestroyAPIView):
    permission_classes = (permissions.IsAuthenticated, IsProductPhotoOwner)
    queryset = models.Photo.objects.all()
    serializer_class = serializers.PhotoSerializer

    def destroy(self, request, *args, **kwargs):
        cache.delete('getself/' + str(self.request.user))
        for key in cache.keys('products/all/*'):
            cache.delete(key)
        instance = self.get_object()
        return Response(self.perform_destroy(instance), status=status.HTTP_204_NO_CONTENT)


class GetCategoryProducts(generics.ListAPIView):
    pagination_class = PagesPagination
    permission_classes = (permissions.AllowAny,)
    serializer_class = serializers.ShortProductSerializer

    def get_queryset(self):
        category_clug = self.request.query_params.get('slug')
        return models.Product.objects.filter(status='Active', category=models.Category.objects.get(slug=category_clug))
