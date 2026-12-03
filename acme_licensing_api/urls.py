"""
URL configuration for acme_licensing_api project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import: from my_app import views
    2. Add a URL to urlpatterns: path('', views.home, name='home')
Class-based views
    1. Add an import: from other_app.views import Home
    2. Add a URL to urlpatterns: path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns: path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from acme_licensing_api.views import *

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('products/', include('products.urls')),
    path('customers/', include('customers.urls')),
    path('exceptionlog/', include('exceptionlog.urls')),
    path('trials/', include('trials.urls')),
    path('licenses/', include('licenses.urls')),
    path('server-fault-test/', server_fault_view),
    path('api/', include('restapi.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)  # TODO: check if this is OK for deployment