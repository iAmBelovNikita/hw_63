from django.db.models import F
from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from api.permissions import IsAuthorOrReadOnly
from api.serializers import CommentSerializer, PostSerializer
from insta_app.models import Comment, Like, Post


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class LikeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        post = get_object_or_404(Post, pk=kwargs.get('pk'))
        like, created = Like.objects.get_or_create(user=request.user, post=post)
        if created:
            Post.objects.filter(pk=post.pk).update(likes_count=F('likes_count') + 1)
        post.refresh_from_db(fields=['likes_count'])
        return Response(
            {'liked': True, 'likes_count': post.likes_count},
            status=201 if created else 200,
        )

    def delete(self, request, *args, **kwargs):
        post = get_object_or_404(Post, pk=kwargs.get('pk'))
        deleted_count, _ = Like.objects.filter(user=request.user, post=post).delete()
        if deleted_count:
            Post.objects.filter(pk=post.pk).update(likes_count=F('likes_count') - 1)
        post.refresh_from_db(fields=['likes_count'])
        return Response({'liked': False, 'likes_count': post.likes_count})


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def get_queryset(self):
        queryset = Comment.objects.all()
        post_id = self.request.query_params.get('post')
        if post_id:
            queryset = queryset.filter(post_id=post_id)
        return queryset

    def perform_create(self, serializer):
        comment = serializer.save(author=self.request.user)
        Post.objects.filter(pk=comment.post_id).update(
            comments_count=F('comments_count') + 1
        )

    def perform_destroy(self, instance):
        post_id = instance.post_id
        instance.delete()
        Post.objects.filter(pk=post_id).update(
            comments_count=F('comments_count') - 1
        )