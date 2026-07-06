from django import forms

from accounts.forms import BootstrapMixin
from .models import Post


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