from django.urls import path
from django.views.decorators.cache import cache_page
from . import views

urlpatterns = [
    # path('products/<int:pk>/', cache_page(60*10)(views.GetUserProductsView.as_view()), name='get_user'),
    path('updateuser/<int:pk>/', views.UpdateUserView.as_view(), name='update_user'),
    path('getself/', cache_page(60*10)(views.GetSelf.as_view()), name='users_view'),
    path('getdetailuser/', cache_page(60*10)(views.GetDetailUser.as_view()), name='users_view'),
    path('review/', views.CreateReviewView.as_view(), name='create_review')
]
