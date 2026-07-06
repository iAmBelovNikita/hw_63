from django.contrib.auth import login, get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, ListView, UpdateView

from insta_app.models import Post
from .forms import RegisterForm, ProfileEditForm
from .models import Follow, Profile


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('index')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response


class UserSearchView(ListView):
    template_name = 'accounts/user_search.html'
    context_object_name = 'users'
    paginate_by = 10

    def get_queryset(self):
        query = self.request.GET.get('q', '').strip()
        if not query:
            return get_user_model().objects.none()
        return (
            get_user_model().objects
            .filter(
                Q(username__icontains=query)
                | Q(email__icontains=query)
                | Q(profile__name__icontains=query)
            )
            .select_related('profile')
            .order_by('username')
            .distinct()
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['q'] = self.request.GET.get('q', '').strip()
        return context


class UserDetailView(ListView):
    template_name = 'accounts/user_detail.html'
    context_object_name = 'posts'
    paginate_by = 12

    def dispatch(self, request, *args, **kwargs):
        self.profile_user = get_object_or_404(get_user_model(), pk=self.kwargs['pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Post.objects.filter(author=self.profile_user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile_user'] = self.profile_user
        context['is_own_profile'] = self.request.user == self.profile_user
        context['is_following'] = (
            self.request.user.is_authenticated
            and Follow.objects.filter(
                follower=self.request.user, following=self.profile_user
            ).exists()
        )
        return context


class FollowView(LoginRequiredMixin, View):
    def post(self, request, pk):
        target = get_object_or_404(get_user_model(), pk=pk)
        if target != request.user:
            _, created = Follow.objects.get_or_create(
                follower=request.user, following=target
            )
            if created:
                Profile.objects.filter(user=request.user).update(
                    following_count=F('following_count') + 1
                )
                Profile.objects.filter(user=target).update(
                    followers_count=F('followers_count') + 1
                )
        return redirect('user_detail', pk=pk)


class UnfollowView(LoginRequiredMixin, View):
    def post(self, request, pk):
        target = get_object_or_404(get_user_model(), pk=pk)
        deleted, _ = Follow.objects.filter(
            follower=request.user, following=target
        ).delete()
        if deleted:
            Profile.objects.filter(user=request.user).update(
                following_count=F('following_count') - 1
            )
            Profile.objects.filter(user=target).update(
                followers_count=F('followers_count') - 1
            )
        return redirect('user_detail', pk=pk)


class ProfileEditView(LoginRequiredMixin, UpdateView):
    form_class = ProfileEditForm
    template_name = 'accounts/profile_edit.html'

    def get_object(self, queryset=None):
        return self.request.user.profile

    def get_success_url(self):
        return reverse('user_detail', kwargs={'pk': self.request.user.pk})