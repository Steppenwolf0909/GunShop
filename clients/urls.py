from django.urls import path
from django.views.decorators.cache import cache_page
from . import views
from django.utils.decorators import method_decorator

urlpatterns = [
    # path('products/<int:pk>/', cache_page(60*10)(views.GetUserProductsView.as_view()), name='get_user'),
    path('updateuser/<int:pk>/', views.UpdateUserView.as_view(), name='update_user'),
    path('getself/', views.GetSelf.as_view(), name='users_view'),
    path('getdetailuser/<int:pk>/', views.GetDetailUser.as_view(), name='users_view'),
    path('review/', views.CreateReviewView.as_view(), name='create_review')
]


# def clearCache(func):
#     from django.core.cache import cache
#
#     def wrapper():
#
#         func()
#         end = time.time()
#         print('[*] Время выполнения: {} секунд.'.format(end-start))
#     return wrapper