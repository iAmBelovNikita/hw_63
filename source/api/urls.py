from django.urls import include, path
from rest_framework import routers

from api.views import CommentViewSet, LikeView, PostViewSet

router = routers.DefaultRouter()
router.register(r'posts', PostViewSet)
router.register(r'comments', CommentViewSet)

urlpatterns = [
    path('posts/<int:pk>/like/', LikeView.as_view(), name='post_like_api'),
    path('', include(router.urls)),
]