from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import generics

from . import serializers
# Create your views here.
from .models import User, Review
from .permission import IsOwner


# получение самого себя после авторизации
class GetSelf(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    def get(self, request):
        serializer = serializers.DetailUserSerializer(request.user, many=False)
        return Response(serializer.data)


# редактирование только САМОГО СЕБЯ!!!
class UpdateUserView(generics.UpdateAPIView):
    permission_classes = (permissions.IsAuthenticated, IsOwner)
    serializer_class = serializers.UserSerializer
    queryset = User.objects.all()


# создать отзыв
class CreateReviewView(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = serializers.ReviewSerializer
    queryset = Review.objects.all()

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)



# карточка пользователя для других пользователей
class GetDetailUser(generics.RetrieveAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = serializers.DetailUserSerializer
    queryset = User.objects.all()
