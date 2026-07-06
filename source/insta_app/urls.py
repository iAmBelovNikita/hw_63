from django.urls import path

from .views import IndexView, PostCreateView

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('posts/create/', PostCreateView.as_view(), name='post_create'),
]