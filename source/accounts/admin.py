from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

from .models import Profile


class ProfileInline(admin.StackedInline):
    model = Profile
    fields = ['avatar', 'name', 'bio', 'phone', 'gender',
              'posts_count', 'followers_count', 'following_count']


class UserWithProfileAdmin(UserAdmin):
    inlines = [ProfileInline]


User = get_user_model()
admin.site.unregister(User)
admin.site.register(User, UserWithProfileAdmin)