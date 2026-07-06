from django.contrib import admin

from .models import Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['id', 'author', 'description', 'likes_count', 'comments_count', 'created_at']
    list_filter = ['created_at', 'author']