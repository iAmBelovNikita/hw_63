from django.contrib.auth import login, get_user_model
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView

from insta_app.models import Post
from .forms import RegisterForm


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
        return context