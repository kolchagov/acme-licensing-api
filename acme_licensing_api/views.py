from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.generic import TemplateView

from products.models import Product


class HomeView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        products =  Product.objects.order_by('code')
        return { 'products': products }

def server_fault_view(request: HttpRequest) -> HttpResponse:
    raise RuntimeError()

