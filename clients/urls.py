from django.urls import path
from . import views


urlpatterns = [
    path('updateuser/<int:pk>/', views.UpdateUserView.as_view(), name='update_user'),
    path('getself/', views.GetSelf.as_view(), name='users_view'),
    path('getdetailuser/<int:pk>/', views.GetDetailUser.as_view(), name='users_view'),
    path('review/', views.CreateReviewView.as_view(), name='create_review')
]


