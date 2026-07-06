from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView

from accounts.models import Follow
from .forms import PostForm, CommentForm
from .models import Post, Like, Comment


class IndexView(ListView):
    model = Post
    template_name = 'insta_app/index.html'
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Post.objects.none()
        following_ids = Follow.objects.filter(
            follower=self.request.user
        ).values_list('following_id', flat=True)
        return (
            Post.objects
            .filter(author_id__in=following_ids)
            .select_related('author', 'author__profile')
        )


class PostDetailView(DetailView):
    model = Post
    template_name = 'insta_app/post_detail.html'
    context_object_name = 'post'

    def get_queryset(self):
        return Post.objects.select_related('author', 'author__profile')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_liked'] = (
            self.request.user.is_authenticated
            and Like.objects.filter(user=self.request.user, post=self.object).exists()
        )
        context.setdefault('form', CommentForm())
        return context


class PostLikeView(LoginRequiredMixin, View):
    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        like, created = Like.objects.get_or_create(user=request.user, post=post)
        if created:
            Post.objects.filter(pk=post.pk).update(likes_count=F('likes_count') + 1)
        else:
            like.delete()
            Post.objects.filter(pk=post.pk).update(likes_count=F('likes_count') - 1)
        return redirect('post_detail', pk=pk)


class CommentCreateView(LoginRequiredMixin, CreateView):
    form_class = CommentForm
    template_name = 'insta_app/post_detail.html'

    def dispatch(self, request, *args, **kwargs):
        self.post_obj = get_object_or_404(Post, pk=self.kwargs['pk'])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.post = self.post_obj
        form.instance.author = self.request.user
        response = super().form_valid(form)
        Post.objects.filter(pk=self.post_obj.pk).update(
            comments_count=F('comments_count') + 1
        )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['post'] = self.post_obj
        context['is_liked'] = (
            self.request.user.is_authenticated
            and Like.objects.filter(user=self.request.user, post=self.post_obj).exists()
        )
        return context

    def get_success_url(self):
        return self.post_obj.get_absolute_url()


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'insta_app/post_form.html'
    success_url = reverse_lazy('index')

    def form_valid(self, form):
        form.instance.author = self.request.user
        response = super().form_valid(form)
        profile = self.request.user.profile
        profile.posts_count += 1
        profile.save(update_fields=['posts_count'])
        return response


class CommentDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Comment
    template_name = 'insta_app/comment_confirm_delete.html'
    context_object_name = 'comment'

    def test_func(self):
        return self.get_object().author == self.request.user

    def form_valid(self, form):
        post_id = self.object.post_id
        response = super().form_valid(form)
        Post.objects.filter(pk=post_id).update(
            comments_count=F('comments_count') - 1
        )
        return response

    def get_success_url(self):
        return reverse('post_detail', kwargs={'pk': self.object.post_id})