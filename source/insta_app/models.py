from django.db import models
from django.contrib.auth import get_user_model
from django.urls import reverse


class Post(models.Model):
    author = models.ForeignKey(
        get_user_model(),
        related_name='posts',
        on_delete=models.CASCADE,
    )
    image = models.ImageField(upload_to='post_pics')
    description = models.TextField(blank=True)
    likes_count = models.PositiveIntegerField(default=0)
    comments_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Post {self.pk} by {self.author.username}'

    def get_absolute_url(self):
        return reverse('post_detail', kwargs={'pk': self.pk})

    class Meta:
        db_table = 'post'
        ordering = ['-created_at']