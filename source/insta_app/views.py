from django.views.generic import TemplateView


class IndexView(TemplateView):
    template_name = 'insta_app/index.html'