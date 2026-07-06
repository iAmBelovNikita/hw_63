from django.urls import path

from .views import IndexView, PostDetailView, PostCreateView, PostLikeView

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('posts/create/', PostCreateView.as_view(), name='post_create'),
    path('posts/<int:pk>/', PostDetailView.as_view(), name='post_detail'),
    path('posts/<int:pk>/like/', PostLikeView.as_view(), name='post_like'),
]