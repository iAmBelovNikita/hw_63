from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

from .models import Profile, Follow


class ProfileInline(admin.StackedInline):
    model = Profile
    fields = ['avatar', 'name', 'bio', 'phone', 'gender',
              'posts_count', 'followers_count', 'following_count']


class UserWithProfileAdmin(UserAdmin):
    inlines = [ProfileInline]


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ['id', 'follower', 'following', 'created_at']


User = get_user_model()
admin.site.unregister(User)
admin.site.register(User, UserWithProfileAdmin)