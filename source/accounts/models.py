from django.db import models
from django.contrib.auth import get_user_model


class Profile(models.Model):
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]

    user = models.OneToOneField(
        get_user_model(),
        related_name='profile',
        on_delete=models.CASCADE,
    )
    avatar = models.ImageField(upload_to='user_pics')
    name = models.CharField(max_length=150, blank=True)
    bio = models.TextField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    posts_count = models.PositiveIntegerField(default=0)
    followers_count = models.PositiveIntegerField(default=0)
    following_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f'Profile - {self.user.username}'

    class Meta:
        db_table = 'profile'


class Follow(models.Model):
    follower = models.ForeignKey(
        get_user_model(),
        related_name='following',
        on_delete=models.CASCADE,
    )
    following = models.ForeignKey(
        get_user_model(),
        related_name='followers',
        on_delete=models.CASCADE,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.follower.username} -> {self.following.username}'

    class Meta:
        db_table = 'follow'
        unique_together = ('follower', 'following')