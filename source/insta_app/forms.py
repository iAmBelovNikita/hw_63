from django import forms

from accounts.forms import BootstrapMixin
from .models import Post, Comment


class PostForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Post
        fields = ['image', 'description']
        labels = {
            'image': 'Image',
            'description': 'Caption',
        }
        widgets = {
            'description': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Write a caption...',
            }),
        }


class CommentForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        labels = {'content': 'Add a comment'}
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 2,
                'placeholder': 'Write a comment...',
            }),
        }