from django.views.generic import TemplateView


class HomeView(TemplateView):
    template_name = 'insta_app/index.html'