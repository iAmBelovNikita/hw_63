from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .forms import LoginForm
from .views import (
    RegisterView,
    UserSearchView,
    UserDetailView,
    FollowView,
    UnfollowView,
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(authentication_form=LoginForm), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('users/search/', UserSearchView.as_view(), name='user_search'),
    path('users/<int:pk>/', UserDetailView.as_view(), name='user_detail'),
    path('users/<int:pk>/follow/', FollowView.as_view(), name='follow'),
    path('users/<int:pk>/unfollow/', UnfollowView.as_view(), name='unfollow'),
]