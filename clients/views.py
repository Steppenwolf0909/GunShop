from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import generics

from . import serializers
# Create your views here.
from .models import User, Review
from .permission import IsOwner
from django.core.exceptions import ValidationError
from rest_framework import status
from django.core.cache import cache

from pprint import pprint
# получение самого себя после авторизации
class GetSelf(APIView):
    permission_classes = (permissions.IsAuthenticated, IsOwner)

    def get(self, request):
        cache_data = cache.get('getself/' + str(request.user))
        if cache_data:
            return Response(cache_data)
        serializer = serializers.DetailUserYourselfSerializer(request.user, many=False, context={'request': request})
        cache.set('getself/' + str(request.user), serializer.data)
        return Response(serializer.data)



# редактирование только САМОГО СЕБЯ!!!
class UpdateUserView(generics.UpdateAPIView):
    permission_classes = (permissions.IsAuthenticated, IsOwner)
    serializer_class = serializers.UpdateUserSerializer
    queryset = User.objects.all()

    def patch(self, request, *args, **kwargs):
        update_user = self.partial_update(request, *args, **kwargs)
        cache.delete('getself/' + str(request.user))
        cache.delete('getdetailuser/' + str(update_user.data['id']))
        return update_user



# создать отзыв
class CreateReviewView(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = serializers.SendReviewSerializer
    queryset = Review.objects.all()

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cache.delete('getself/' + str(serializer.validated_data['recipient']))
        try:
            self.perform_create(serializer)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response(str(e), status=status.HTTP_400_BAD_REQUEST)


# карточка пользователя для других пользователей
class GetDetailUser(generics.RetrieveAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = serializers.DetailUserSerializer
    queryset = User.objects.all()

    def retrieve(self, request, *args, **kwargs):
        cache_data = cache.get('getdetailuser/' + str(kwargs['pk']))
        if cache_data:
            return Response(cache_data)
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        cache.set('getdetailuser/' + str(kwargs['pk']), serializer.data)
        return Response(serializer.data)


    # @custom_caching(path='getdetailuser/')
    # def retrieve(self, request, *args, **kwargs):
    #     instance = self.get_object()
    #     serializer = self.get_serializer(instance)
    #     return serializer.data

