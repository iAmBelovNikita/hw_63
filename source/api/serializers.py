from rest_framework import serializers

from insta_app.models import Comment, Post


class PostSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = [
            'id',
            'author',
            'image',
            'description',
            'likes_count',
            'comments_count',
            'created_at',
        ]
        read_only_fields = ['author', 'likes_count', 'comments_count']

class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = [
            'id',
            'post',
            'author',
            'content',
            'created_at',
        ]
        read_only_fields = ['author']